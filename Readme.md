# Title: Drogheda Town Bus Route Planner using Neo4j Graph Data Base
----
## Objectives:
### Main objective of the work is to prepare a graph database of Drogheda Town bus service route planner and perform analysis, and find the optimized desired point to point travel routes.
## Secondary Objectives
- To find the tube map for the Drogheda Town Bus
- To extract the stations, routes and their associated connections
- Connect the database to Neo4j using local host using Visual Studio code 
- Load the database with dataset files such as follows:
    - stations.csv
    - lines.csv
    - connections.csv
- Check for the proper connections of all nodes via. the routes and also check for teh existense of unconnected nodes
- To prepare a statistics code for analyzing the basic statistics such as follows:
    - Total number of nodes (stationa)
    - Total number of lines (routes)
    - Count of relations with respect to routes
    - No. of sttions by zone 
    -Top 5 connected stations
- Visualize the data for
     - The counts of routes in a Bar chart
     - The pie chart for the distribution of routes with respect to number of stations 
- To prepare a planner for planning and finding the optimized route between the two stations such as :
    - The finding the shortest path for travel betwen 2 stations as desired by the user
    - Visualize the time for travel between the stations given above.

## The Dataset
The dataset for the project was selected from the transport Ireland website, the link of which is given below:
https://www.transportforireland.ie/plan-a-journey/network-maps/drogheda-town-bus-services/

![alt text](image.png)\
Figure a. The route map of Drogheda town bus service

The original image file of same is also available in the git repository.

The dataset extracted from the file are as follows:
- stations.csv - 64 stations
- lines.csv - 8 lines
- connections.csv - 84 connections

## The Code 
The code for the work is done in three parts as mentioned in the guidelines :
 1. data_load.py
 - The python file can be run directly from the terminal as shown below:

 C:\Users\vishn\OneDrive\Desktop\arch>python data_load.py

Connected to Neo4j at neo4j://localhost\
Cleared graph: 72 nodes deleted\
Loading 64 stations\
Loading 8 lines\
Loading 84 connections\
Loaded 84 ROUTE relationships, skipped 0\
All stations are connected.\
Data load for Drogheda bus network complete.\

The query to see all teh nodes and relation ship together can be queried through the below :\

**MATCH (start:Station)-[r:ROUTE]->(end:Station)**\
**RETURN start, r, end**
The image of graphical representation from Neo4j is given below:

![alt text](image-1.png)\
Figure b. The nodes and relations\

Similarly, the single bus route and teh connected stations with their relationships can be done using a query listed below. This query corresponds to the D2 Bus route.\

![alt text](image-6.png)\
Figure c. The nodes and relationships for bus route D2
2. statistics.py

The file statistics.py is alo executed in terminal and teh results of which are given below:


C:\Users\vishn\OneDrive\Desktop\arch>python statistics.py\
Connected to Neo4j at neo4j://localhost\
Calculating node counts by label\
Node counts:\
  Label  Count\
Station     64\
   Line      8\

Calculating relationship counts\
Relationship counts:\
 Type Line  Count\
ROUTE  101     16\
ROUTE  168      6\
ROUTE 173N      9\
ROUTE 173S     15\
ROUTE   D1     11\
ROUTE   D2     12\
ROUTE   D4      6\
ROUTE   D5      9\
Saved ROUTE relationships bar chart to 'route_counts.png'\
Saved ROUTE distribution pie chart to 'route_distribution_pie.png'\

Calculating stations by zone\
Stations by zone:\
 Zone  Count\
    1     37\
    2     10\
    3     12\
    4      5\

Calculating station connectivity\
Station connectivity (top 5):\
 StationID               StationName  Connections\
         1      Drogheda Bus Station           10\
        64 Southgate Shopping Centre            8\
         2      Drogheda West Street            6\
        14                Colpe Road            6\
        16               Scotch Hall            6\

Checking for unconnected stations\
All stations are connected.\

The visualizations developed are given below:\
![alt text](image-2.png)\
Figure 1. Bar Chart showing no. of relations by bus route\

![alt text](image-3.png)\
Figure 2. Pie chart showing the distribution of relationships with respect to the bus routes\

3. planner.py 

In this section, the planner will help to find the shortest path of travel with respect to the following conditions :
    - The origin and destination station given by the user which can be selected from the list of stations
    - The transport by single bus or multiple busses 
Followig to this, the visualization of the time to travel will also be displayed using a bar chart. The code runing process using terminal is given below:

C:\Users\vishn\OneDrive\Desktop\arch>python planner.py

=== Drogheda Bus Route Planner ===\

Creating graph projection\

Available stations:\
+------+-----------------------------------------+\
|   ID | Name                                    |\
|------+-----------------------------------------|\
|    1 | Drogheda Bus Station                    |\
|    2 | Drogheda West Street                    |\
|    3 | St. Peters Church                       |\
|    4 | Dominick Street opp Church              |\
|    5 | St. Finians Park                        |\
|    6 | Rowan Heights                           |\
|    7 | Mary Street                             |\
|    8 | Dublin Road Bryanstown                  |\
|    9 | Dublin Road Bryanstown Village          |\
|   10 | Dublin Road Black Bull                  |\
|   11 | Dublin Road Five Oaks                   |\
|   12 | Dublin Road Deepforde                   |\
|   13 | Dublin Road Moorehall Lodge             |\
|   14 | Colpe Road                              |\
|   15 | St. Mary's Hospital                     |\
|   16 | Scotch Hall                             |\
|   17 | Weirhope                                |\
|   18 | Drogheda Grammar School                 |\
|   19 | Tower Cross                             |\
|   20 | Mornington Court                        |\
|   21 | Mornington Coney Hall                   |\
|   22 | Donacarney                              |\
|   23 | Castle Glen                             |\
|   24 | Eastham Road                            |\
|   25 | The Cloisters/Village Hotel             |\
|   26 | Bettystown McDonaghs Pub/Tesco          |\
|   27 | Bettystown Neptune Hotel                |\
|   28 | Golf Links Road                         |\
|   29 | Fairways Lawn                           |\
|   30 | Bettystown Brookside                    |\
|   31 | Laytown Church                          |\
|   32 | Laytown Inse Bay/Race Track             |\
|   33 | Laytown Creevelea House                 |\
|   34 | Laytown Meadowview                      |\
|   35 | Marion Park Costcutter Shop             |\
|   36 | Ballsgrove No 230                       |\
|   37 | Drogheda opp Hillview Estate            |\
|   38 | Fishermanswarf                          |\
|   39 | Upper Mell                              |\
|   40 | Drogheda Institute of Further Education |\
|   41 | Ballymakenny College                    |\
|   42 | Moneymore No 7                          |\
|   43 | Bothar Brugha Cross Lane                |\
|   44 | Drogheda Hospital                       |\
|   45 | Shamrock Villas                         |\
|   46 | Crushrod Avenue                         |\
|   47 | Grennan's Bar                           |\
|   48 | Newfoundwell Road                       |\
|   49 | St. Joseph's School                     |\
|   50 | Aston Entrance                          |\
|   51 | Cherrywood Drive                        |\
|   52 | Termonabbey George's Street             |\
|   53 | North Road Mother Hughes                |\
|   54 | North Road Smiths                       |\
|   55 | North Road Petrol Station               |\
|   56 | Brookville No 7                         |\
|   57 | Hardman's Garden                        |\
|   58 | Termonabbey Aston Village               |\
|   59 | Presentation School                     |\
|   60 | Newtown Road Convent School             |\
|   61 | Scarlet Street Old Fire Station         |\
|   62 | Drogheda M1 Retail Park                 |\
|   63 | Rathmullen Road opp Playground          |\
|   64 | Southgate Shopping Centre               |\
+------+-----------------------------------------+\


Origin station: Rowan Heights\
Selected origin: Rowan Heights (ID: 6)\
Destination station: Castle Glen\
Selected destination: Castle Glen (ID: 23)\

Prefer single bus route? (y/n, default: n): y\
No path found between the specified stations.\

![alt text](image-4.png)\

Figure 3. The image showing the screen shot of output from the table giving the stops and required time duration. The total time for travel within this nodes(stations ) are also provided above the table.
The image showing the time for travel is also provided below:

![alt text](image-5.png)\
Figure 4. The image showing the duration for the travel betwee the origin station Rowan Heights adn Destination station: Castle Glen

## Conclusion
The route planner for the Drogheda Town Bus service was prepared using Neo4j and the same is statistically analyzed and the optimum path finder between the two stations are also found out. The time duration for the same and the change in bus with the total time duration for the travel was also found out with the path. This will also help the users to see the possibility of single or multiple bus for their travel purpose.