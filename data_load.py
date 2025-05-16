#!/usr/bin/env python3
import pandas as pd
from neo4j import GraphDatabase

# --- Neo4j setup ---
URI = "neo4j://localhost"
AUTH = ("neo4j", "1Password")
driver = GraphDatabase.driver(URI, auth=AUTH)
driver.verify_connectivity()
print(f"Connected to Neo4j at {URI}")

# clean by deleting the existing graphs
summary = driver.execute_query("MATCH (n) DETACH DELETE n").summary
print(f"Cleared graph: {summary.counters.nodes_deleted} nodes deleted")

# station creation and loading
stations = pd.read_csv("stations.csv")
print(f"Loading {len(stations)} stations")

for _, row in stations.iterrows():
    driver.execute_query(
        """
        CREATE (s:Station {
            id: $id,
            name: $name,
            zone: $zone,
            type: $type,
            landmark: $landmark
        })
        """,
        id=int(row['id']),
        name=row['name'],
        zone=int(row['zone']),
        type=row['type'],
        landmark=row['landmark'] if pd.notna(row['landmark']) else ''
    )

# line creationn and loading
lines = pd.read_csv("lines.csv")
print(f"Loading {len(lines)} lines")

for _, row in lines.iterrows():
    driver.execute_query(
        """
        CREATE (l:Line {
            id: $id,
            name: $name
        })
        """,
        id=row['line'],
        name=row['name']
    )

# connections between stations creation and loading
connections = pd.read_csv("connections.csv")
valid_stations = set(stations['id'])
valid_lines = set(lines['line'])
print(f"Loading {len(connections)} connections")

skipped = 0
for _, row in connections.iterrows():
    s1 = int(row['station1'])
    s2 = int(row['station2'])
    line = row['line']
    
    if s1 not in valid_stations or s2 not in valid_stations:
        print(f"Warning: Invalid station ID {s1} or {s2} in connection. Skipping.")
        skipped += 1
        continue
    if line not in valid_lines:
        print(f"Warning: Invalid line {line} in connection. Skipping.")
        skipped += 1
        continue
    
    driver.execute_query(
        """
        MATCH (s1:Station {id: $s1}), (s2:Station {id: $s2})
        CREATE (s1)-[:ROUTE {
            line: $line,
            time: $time
        }]->(s2)
        """,
        s1=s1,
        s2=s2,
        line=line,
        time=int(row['time'])
    )

print(f"Loaded {len(connections) - skipped} ROUTE relationships, skipped {skipped}")

# unconnected stations are checked 
records, _, _ = driver.execute_query(
    """
    MATCH (n:Station)
    WHERE NOT (n)-[:ROUTE]-()
    RETURN n.id, n.name
    ORDER BY n.id
    """
)
if records:
    print("Warning: Found unconnected stations:")
    for record in records:
        print(f"Station ID: {record['n.id']}, Name: {record['n.name']}")
else:
    print("All stations are connected.")

driver.close()
print(" Data load for Drogheda bus network complete.")