#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
from neo4j import GraphDatabase

# --- Neo4j setup ---
URI = "neo4j://localhost"
AUTH = ("neo4j", "1Password")
driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()
print(f"Connected to Neo4j at {URI}")

# total number of nodes in the relationship
print("Calculating node counts by label")
records, _, _ = driver.execute_query(
    """
    MATCH (n)
    RETURN labels(n) AS Label, COUNT(n) AS Count
    ORDER BY Count DESC
    """
)
node_counts = pd.DataFrame([(r['Label'][0], r['Count']) for r in records], columns=['Label', 'Count'])
print("Node counts:")
print(node_counts.to_string(index=False))

# count of relations wrt type and line
print("\nCalculating relationship counts")
records, _, _ = driver.execute_query(
    """
    MATCH ()-[r]->()
    RETURN type(r) AS Type, r.line AS Line, COUNT(r) AS Count
    ORDER BY Type, Line
    """
)
rel_counts = pd.DataFrame([(r['Type'], r['Line'] if r['Line'] else 'N/A', r['Count']) for r in records],
                          columns=['Type', 'Line', 'Count'])
print("Relationship counts:")
print(rel_counts.to_string(index=False))

# bar chart visualization of count of bus routes 
route_counts = rel_counts[rel_counts['Type'] == 'ROUTE']
if not route_counts.empty:
    plt.figure(figsize=(8, 4))
    plt.bar(route_counts['Line'], route_counts['Count'], color='lightgreen')
    plt.title('ROUTE Relationships by Bus Route')
    plt.xlabel('Bus Route')
    plt.ylabel('Count')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('route_counts.png')
    plt.close()
    print("Saved ROUTE relationships bar chart to 'route_counts.png'")

# pie chart visualization of route counts
if not route_counts.empty:
    plt.figure(figsize=(6, 6))
    plt.pie(route_counts['Count'], labels=route_counts['Line'], autopct='%1.1f%%', colors=plt.cm.Pastel1.colors)
    plt.title('Distribution of ROUTE Relationships by Bus Route')
    plt.savefig('route_distribution_pie.png')
    plt.close()
    print("Saved ROUTE distribution pie chart to 'route_distribution_pie.png'")

# count of stations wrt zones
print("\nCalculating stations by zone")
records, _, _ = driver.execute_query(
    """
    MATCH (n:Station)
    RETURN n.zone AS Zone, COUNT(n) AS Count
    ORDER BY Zone
    """
)
zone_counts = pd.DataFrame([(r['Zone'], r['Count']) for r in records], columns=['Zone', 'Count'])
print("Stations by zone:")
print(zone_counts.to_string(index=False))

# finding the station with top connections maximum 5
print("\nCalculating station connectivity")
records, _, _ = driver.execute_query(
    """
    MATCH (n:Station)
    OPTIONAL MATCH (n)-[:ROUTE]-()
    RETURN n.id AS StationID, n.name AS StationName, COUNT(*) AS Connections
    ORDER BY Connections DESC, n.id
    """
)
station_degrees = pd.DataFrame([(r['StationID'], r['StationName'], r['Connections']) for r in records],
                              columns=['StationID', 'StationName', 'Connections'])
print("Station connectivity (top 5):")
print(station_degrees.head().to_string(index=False))

# checking for  unconnected stations
print("\nChecking for unconnected stations")
records, _, _ = driver.execute_query(
    """
    MATCH (n:Station)
    WHERE NOT (n)-[:ROUTE]-()
    RETURN n.id AS StationID, n.name AS StationName
    ORDER BY n.id
    """
)
if records:
    print("unconnected stations present:")
    for r in records:
        print(f"Station ID: {r['StationID']}, Name: {r['StationName']}")
else:
    print("All stations are connected")

driver.close()
print("Statistical Analysis completed")