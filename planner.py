#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
from neo4j import GraphDatabase
from tabulate import tabulate

# --- Neo4j setup ---
URI = "neo4j://localhost"
AUTH = ("neo4j", "1Password")
driver = GraphDatabase.driver(URI, auth=AUTH)

def list_stations():
    """List all stations with IDs and names."""
    try:
        records, _, _ = driver.execute_query(
            "MATCH (s:Station) RETURN s.id, s.name ORDER BY s.id"
        )
        stations = [(r['s.id'], r['s.name']) for r in records]
        print("\nAvailable stations:")
        print(tabulate(stations, headers=['ID', 'Name'], tablefmt='psql'))
        return stations
    except Exception as e:
        print(f"Error listing stations: {str(e)}")
        return []

def validate_station(identifier, by_name=True):
    """Validate station by name or ID, return ID and name."""
    if by_name:
        query = """
        MATCH (s:Station)
        WHERE toLower(s.name) = toLower($identifier)
        RETURN s.id AS StationID, s.name AS StationName
        """
    else:
        query = """
        MATCH (s:Station {id: $identifier})
        RETURN s.id AS StationID, s.name AS StationName
        """
    try:
        records, _, _ = driver.execute_query(query, identifier=identifier)
        if not records:
            raise ValueError(f"No station found for {'name' if by_name else 'ID'}: {identifier}")
        return records[0]["StationID"], records[0]["StationName"]
    except Exception as e:
        raise ValueError(f"Error validating station {identifier}: {str(e)}")

def find_shortest_path(source_id, target_id, single_route=False):
    """Find shortest path, optionally preferring single bus route."""
    try:
        if single_route:
            # shortest path with single bus route
            records, _, _ = driver.execute_query(
                """
                MATCH (source:Station {id: $source_id}), (target:Station {id: $target_id})
                CALL gds.shortestPath.dijkstra.stream('busNetwork', {
                    sourceNode: source,
                    targetNode: target,
                    relationshipWeightProperty: 'time'
                })
                YIELD path
                WITH path, relationships(path) AS rels
                WHERE ALL(r1 IN rels WHERE ALL(r2 IN rels WHERE r1.line = r2.line))
                UNWIND nodes(path) AS n
                MATCH (n)-[r:ROUTE]->(m)
                WHERE m IN nodes(path)
                RETURN n.id AS StationID, n.name AS StationName, r.line AS BusRoute, r.time AS TravelTime
                ORDER BY n.id
                LIMIT 100
                """,
                source_id=source_id,
                target_id=target_id
            )
        else:
            # shortest path allowing multiple routes
            records, _, _ = driver.execute_query(
                """
                MATCH (source:Station {id: $source_id}), (target:Station {id: $target_id})
                CALL gds.shortestPath.dijkstra.stream('busNetwork', {
                    sourceNode: source,
                    targetNode: target,
                    relationshipWeightProperty: 'time'
                })
                YIELD path
                UNWIND nodes(path) AS n
                MATCH (n)-[r:ROUTE]->(m)
                WHERE m IN nodes(path)
                RETURN n.id AS StationID, n.name AS StationName, r.line AS BusRoute, r.time AS TravelTime
                ORDER BY n.id
                """,
                source_id=source_id,
                target_id=target_id
            )
        
        if not records:
            print("No path found between the specified stations.")
            return None
        
        path = [(r['StationID'], r['StationName'], r['BusRoute'], r['TravelTime']) for r in records]
        path_df = pd.DataFrame(path, columns=['StationID', 'StationName', 'BusRoute', 'TravelTime'])
        total_time = path_df['TravelTime'].sum()
        route_changes = sum(path_df['BusRoute'].iloc[i] != path_df['BusRoute'].iloc[i+1] 
                           for i in range(len(path_df)-1)) if len(path_df) > 1 else 0
        print(f"\nShortest path found (total time: {total_time} minutes, route changes: {route_changes}):")
        print(tabulate(path_df, headers='keys', tablefmt='psql', showindex=False))
        return path_df
    except Exception as e:
        print(f"Error finding shortest path: {str(e)}")
        return None

def save_preferred_route(source_id, target_id, single_route=False):
    """Save shortest path as PREFERRED_ROUTE relationships."""
    try:
        if single_route:
            records, _, _ = driver.execute_query(
                """
                MATCH (source:Station {id: $source_id}), (target:Station {id: $target_id})
                CALL gds.shortestPath.dijkstra.stream('busNetwork', {
                    sourceNode: source,
                    targetNode: target,
                    relationshipWeightProperty: 'time'
                })
                YIELD path
                WITH path, relationships(path) AS rels
                WHERE ALL(r1 IN rels WHERE ALL(r2 IN rels WHERE r1.line = r2.line))
                UNWIND relationships(path) AS rel
                MATCH (a:Station)-[rel]->(b:Station)
                MERGE (a)-[:PREFERRED_ROUTE {line: rel.line, time: rel.time}]->(b)
                RETURN a.id AS FromID, a.name AS FromName, b.id AS ToID, b.name AS ToName, rel.line AS BusRoute
                LIMIT 100
                """,
                source_id=source_id,
                target_id=target_id
            )
        else:
            records, _, _ = driver.execute_query(
                """
                MATCH (source:Station {id: $source_id}), (target:Station {id: $target_id})
                CALL gds.shortestPath.dijkstra.stream('busNetwork', {
                    sourceNode: source,
                    targetNode: target,
                    relationshipWeightProperty: 'time'
                })
                YIELD path
                UNWIND relationships(path) AS rel
                MATCH (a:Station)-[rel]->(b:Station)
                MERGE (a)-[:PREFERRED_ROUTE {line: rel.line, time: rel.time}]->(b)
                RETURN a.id AS FromID, a.name AS FromName, b.id AS ToID, b.name AS ToName, rel.line AS BusRoute
                """,
                source_id=source_id,
                target_id=target_id
            )
        
        if records:
            print("\nPreferred route saved:")
            print(tabulate([(r['FromID'], r['FromName'], r['ToID'], r['ToName'], r['BusRoute']) for r in records],
                          headers=['FromID', 'FromName', 'ToID', 'ToName', 'BusRoute'], tablefmt='psql'))
        else:
            print("\nNo preferred route saved (no path found).")
    except Exception as e:
        print(f"Error saving preferred route: {str(e)}")

def visualize_path(path_df, source_name, target_name):
    """Visualize travel times per path segment as a bar chart."""
    if path_df is None or path_df.empty:
        print("No path to visualize.")
        return
    plt.figure(figsize=(10, 4))
    segments = [f"{row['StationName']} → Next" for _, row in path_df.iterrows()]
    plt.bar(segments, path_df['TravelTime'], color='lightblue')
    plt.title(f'Travel Times: {source_name} to {target_name}')
    plt.xlabel('Path Segment')
    plt.ylabel('Travel Time (minutes)')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('path_times.png')
    plt.close()
    print("Saved path travel times bar chart to 'path_times.png'")

def main():
    print("\n=== Drogheda Bus Route Planner ===")
    
    # graph projection
    print("\nCreating graph projection")
    try:
        driver.execute_query(
            """
            CALL gds.graph.project(
                'busNetwork',
                'Station',
                { ROUTE: { properties: 'time' } }
            )
            """
        )
    except Exception as e:
        print(f"Error creating graph projection: {str(e)}")
        driver.close()
        return

    # showing the list of stations to teh user to select from it as the exact name is prefered
    stations = list_stations()
    if not stations:
        print("Cannot proceed without station data.")
        driver.close()
        return

    # getting the input from the user
    print("\nEnter station names or IDs (or 'quit' to exit).")
    print("Use '--id' after input to specify IDs (e.g., '1 --id').")
    
    while True:
        
        origin_input = input("\nOrigin station: ").strip() #ensuring the proper origin station 
        if origin_input.lower() == 'quit':
            break
        
        by_id = '--id' in origin_input.lower()
        origin = origin_input.replace('--id', '').strip() if by_id else origin_input
        
        try:
            source_id, source_name = validate_station(origin, by_name=not by_id)
            print(f"Selected origin: {source_name} (ID: {source_id})") #printing the selected station with its id
        except ValueError as e:
            print(f"Error: {str(e)}")
            continue

        # similar to the above destination station 
        dest_input = input("Destination station: ").strip()
        if dest_input.lower() == 'quit':
            break
        
        by_id = '--id' in dest_input.lower()
        dest = dest_input.replace('--id', '').strip() if by_id else dest_input
        
        try:
            target_id, target_name = validate_station(dest, by_name=not by_id)
            print(f"Selected destination: {target_name} (ID: {target_id})")
        except ValueError as e:
            print(f"Error: {str(e)}")
            continue

        # asking the user whether single bus or connection busses
        route_pref = input("\nPrefer single bus route? (y/n, default: n): ").strip().lower()
        single_route = route_pref == 'y'

        # finding the shortest path using the function defined above
        path_df = find_shortest_path(source_id, target_id, single_route=single_route)

        # prefered route is stored
        if path_df is not None:
            save_preferred_route(source_id, target_id, single_route=single_route)

        # visualizing using the function defined above for the bar chart
        if path_df is not None:
            visualize_path(path_df, source_name, target_name)

        cont = input("\nPlan another route? (y/n, default: y): ").strip().lower()
        if cont == 'n':
            break

    # clearing the existing projections 
    print("\nCleaning up graph projection")
    try:
        driver.execute_query("CALL gds.graph.drop('busNetwork')")
    except Exception as e:
        print(f"Error dropping graph projection: {str(e)}")

    driver.close()
    print(" Route planning complete.")

if __name__ == "__main__":
    main()