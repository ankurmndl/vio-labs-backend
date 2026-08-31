# # # # # import math
# # # # # from ortools.constraint_solver import pywrapcp, routing_enums_pb2

# # # # # from .data_prep import get_optimization_data


# # # # # def haversine(lat1, lon1, lat2, lon2):
# # # # #     R = 6371
# # # # #     phi1, phi2 = math.radians(lat1), math.radians(lat2)
# # # # #     dphi = math.radians(lat2 - lat1)
# # # # #     dlambda = math.radians(lon2 - lon1)

# # # # #     a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
# # # # #     return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


# # # # # def create_distance_matrix(locations):
# # # # #     size = len(locations)
# # # # #     matrix = []

# # # # #     for i in range(size):
# # # # #         row = []
# # # # #         for j in range(size):
# # # # #             if i == j:
# # # # #                 row.append(0)
# # # # #             else:
# # # # #                 d = haversine(
# # # # #                     locations[i]["lat"], locations[i]["lng"],
# # # # #                     locations[j]["lat"], locations[j]["lng"]
# # # # #                 )
# # # # #                 row.append(int(d * 1000))  # meters
# # # # #         matrix.append(row)

# # # # #     return matrix


# # # # # def optimize_routes(lab_id, available_phlebo_ids=None):
# # # # #     data = get_optimization_data(lab_id, available_phlebo_ids)

# # # # #     if "error" in data:
# # # # #         return data

# # # # #     bookings = data["bookings"]
# # # # #     phlebos = data["phlebotomists"]
# # # # #     depot = data["lab"]

# # # # #     if not bookings:
# # # # #         return {"error": "No bookings available"}
# # # # #     if not phlebos:
# # # # #         return {"error": "No phlebotomists available"}

# # # # #     # 🔥 Combine locations (depot + bookings)
# # # # #     locations = [depot] + bookings
# # # # #     distance_matrix = create_distance_matrix(locations)

# # # # #     num_vehicles = len(phlebos)
# # # # #     vehicle_capacities = [p["max_tasks"] for p in phlebos]

# # # # #     manager = pywrapcp.RoutingIndexManager(
# # # # #         len(distance_matrix),
# # # # #         num_vehicles,
# # # # #         0  # depot index
# # # # #     )

# # # # #     routing = pywrapcp.RoutingModel(manager)

# # # # #     # 🔹 Distance callback
# # # # #     def distance_callback(from_index, to_index):
# # # # #         return distance_matrix[
# # # # #             manager.IndexToNode(from_index)
# # # # #         ][
# # # # #             manager.IndexToNode(to_index)
# # # # #         ]

# # # # #     transit_callback_index = routing.RegisterTransitCallback(distance_callback)
# # # # #     routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

# # # # #     # 🔹 Capacity constraint
# # # # #     def demand_callback(from_index):
# # # # #         node = manager.IndexToNode(from_index)
# # # # #         return 0 if node == 0 else 1

# # # # #     demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)

# # # # #     routing.AddDimensionWithVehicleCapacity(
# # # # #         demand_callback_index,
# # # # #         0,
# # # # #         vehicle_capacities,
# # # # #         True,
# # # # #         "Capacity"
# # # # #     )

# # # # #     # 🔹 Solver params
# # # # #     search_params = pywrapcp.DefaultRoutingSearchParameters()
# # # # #     search_params.first_solution_strategy = (
# # # # #         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
# # # # #     )

# # # # #     solution = routing.SolveWithParameters(search_params)

# # # # #     if not solution:
# # # # #         return {"error": "No solution found"}

# # # # #     # 🔥 Build assignment result
# # # # #     assignment = {}

# # # # #     for vehicle_id in range(num_vehicles):
# # # # #         index = routing.Start(vehicle_id)
# # # # #         route = []

# # # # #         while not routing.IsEnd(index):
# # # # #             node = manager.IndexToNode(index)

# # # # #             if node != 0:
# # # # #                 route.append(bookings[node - 1]["id"])

# # # # #             index = solution.Value(routing.NextVar(index))

# # # # #         if route:  # only include non-empty routes
# # # # #             assignment[f"phlebo_{phlebos[vehicle_id]['id']}"] = route

# # # # #     return assignment

# # # # # ABOVE ONE WORKING WITHTOUT TIME ISSUE

# # # # import math

# # # # from ortools.constraint_solver import (
# # # #     pywrapcp,
# # # #     routing_enums_pb2,
# # # # )

# # # # from .data_prep import get_optimization_data
# # # # from .routing import get_osrm_time_matrix


# # # # def haversine(lat1, lon1, lat2, lon2):
# # # #     """
# # # #     Calculate straight-line distance between two coordinates.
# # # #     Returns distance in kilometers.
# # # #     """
# # # #     R = 6371

# # # #     phi1 = math.radians(lat1)
# # # #     phi2 = math.radians(lat2)

# # # #     dphi = math.radians(lat2 - lat1)
# # # #     dlambda = math.radians(lon2 - lon1)

# # # #     a = (
# # # #         math.sin(dphi / 2) ** 2
# # # #         + math.cos(phi1)
# # # #         * math.cos(phi2)
# # # #         * math.sin(dlambda / 2) ** 2
# # # #     )

# # # #     return R * 2 * math.atan2(
# # # #         math.sqrt(a),
# # # #         math.sqrt(1 - a),
# # # #     )


# # # # def create_distance_matrix(locations):
# # # #     """
# # # #     Fallback matrix using Haversine distance.

# # # #     Returns distance in meters.
# # # #     """
# # # #     size = len(locations)
# # # #     matrix = []

# # # #     for i in range(size):
# # # #         row = []

# # # #         for j in range(size):
# # # #             if i == j:
# # # #                 row.append(0)
# # # #                 continue

# # # #             distance_km = haversine(
# # # #                 locations[i]["lat"],
# # # #                 locations[i]["lng"],
# # # #                 locations[j]["lat"],
# # # #                 locations[j]["lng"],
# # # #             )

# # # #             row.append(int(distance_km * 1000))

# # # #         matrix.append(row)

# # # #     return matrix


# # # # def create_travel_time_matrix(locations):
# # # #     """
# # # #     Primary routing matrix.

# # # #     Uses OSRM road travel time in seconds.
# # # #     Falls back to Haversine distance if OSRM
# # # #     is unavailable.
# # # #     """

# # # #     try:
# # # #         matrix = get_osrm_time_matrix(locations)

# # # #         if not matrix:
# # # #             raise RuntimeError("OSRM returned an empty matrix.")

# # # #         return matrix, "OSRM"

# # # #     except Exception as exc:
# # # #         print(
# # # #             f"WARNING: OSRM unavailable. "
# # # #             f"Using Haversine fallback. Error: {exc}"
# # # #         )

# # # #         matrix = create_distance_matrix(locations)

# # # #         return matrix, "HAVERSINE"


# # # # def optimize_routes(lab_id, available_phlebo_ids=None):
# # # #     """
# # # #     Optimize collection routes for a lab.

# # # #     Primary objective:
# # # #         Minimize road travel time using OSRM.

# # # #     Fallback:
# # # #         Use Haversine distance if OSRM is unavailable.
# # # #     """

# # # #     data = get_optimization_data(
# # # #         lab_id,
# # # #         available_phlebo_ids,
# # # #     )

# # # #     if "error" in data:
# # # #         return data

# # # #     bookings = data["bookings"]
# # # #     phlebos = data["phlebotomists"]
# # # #     depot = data["lab"]

# # # #     if not bookings:
# # # #         return {
# # # #             "error": "No bookings available"
# # # #         }

# # # #     if not phlebos:
# # # #         return {
# # # #             "error": "No phlebotomists available"
# # # #         }

# # # #     # ---------------------------------------------------------
# # # #     # Build location list
# # # #     # ---------------------------------------------------------
# # # #     #
# # # #     # Index 0 = laboratory/depot
# # # #     # Index 1+ = collection bookings
# # # #     #
# # # #     locations = [depot] + bookings

# # # #     # ---------------------------------------------------------
# # # #     # Build routing matrix
# # # #     # ---------------------------------------------------------
# # # #     #
# # # #     # Primary:
# # # #     #   OSRM road travel time in seconds
# # # #     #
# # # #     # Fallback:
# # # #     #   Haversine distance in meters
# # # #     #
# # # #     routing_matrix, routing_provider = create_travel_time_matrix(
# # # #         locations
# # # #     )

# # # #     print(
# # # #         f"Routing provider: {routing_provider}"
# # # #     )

# # # #     # ---------------------------------------------------------
# # # #     # Vehicles / phlebotomists
# # # #     # ---------------------------------------------------------

# # # #     num_vehicles = len(phlebos)

# # # #     vehicle_capacities = [
# # # #         p["max_tasks"]
# # # #         for p in phlebos
# # # #     ]

# # # #     # ---------------------------------------------------------
# # # #     # OR-Tools manager
# # # #     # ---------------------------------------------------------

# # # #     manager = pywrapcp.RoutingIndexManager(
# # # #         len(routing_matrix),
# # # #         num_vehicles,
# # # #         0,  # depot index
# # # #     )

# # # #     routing = pywrapcp.RoutingModel(manager)

# # # #     # ---------------------------------------------------------
# # # #     # Travel-time / distance callback
# # # #     # ---------------------------------------------------------

# # # #     def routing_callback(from_index, to_index):
# # # #         from_node = manager.IndexToNode(from_index)
# # # #         to_node = manager.IndexToNode(to_index)

# # # #         return int(
# # # #             routing_matrix[from_node][to_node]
# # # #         )

# # # #     transit_callback_index = (
# # # #         routing.RegisterTransitCallback(
# # # #             routing_callback
# # # #         )
# # # #     )

# # # #     # Minimize total routing cost
# # # #     routing.SetArcCostEvaluatorOfAllVehicles(
# # # #         transit_callback_index
# # # #     )

# # # #     # ---------------------------------------------------------
# # # #     # Capacity constraint
# # # #     # ---------------------------------------------------------

# # # #     def demand_callback(from_index):
# # # #         node = manager.IndexToNode(from_index)

# # # #         # Depot consumes no capacity
# # # #         if node == 0:
# # # #             return 0

# # # #         # Each collection consumes one task
# # # #         return 1

# # # #     demand_callback_index = (
# # # #         routing.RegisterUnaryTransitCallback(
# # # #             demand_callback
# # # #         )
# # # #     )

# # # #     routing.AddDimensionWithVehicleCapacity(
# # # #         demand_callback_index,
# # # #         0,                  # no slack
# # # #         vehicle_capacities,
# # # #         True,               # start cumul at zero
# # # #         "Capacity",
# # # #     )

# # # #     # ---------------------------------------------------------
# # # #     # Solver parameters
# # # #     # ---------------------------------------------------------

# # # #     search_params = (
# # # #         pywrapcp.DefaultRoutingSearchParameters()
# # # #     )

# # # #     search_params.first_solution_strategy = (
# # # #         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
# # # #     )

# # # #     # ---------------------------------------------------------
# # # #     # Solve
# # # #     # ---------------------------------------------------------

# # # #     solution = routing.SolveWithParameters(
# # # #         search_params
# # # #     )

# # # #     if not solution:
# # # #         return {
# # # #             "error": "No solution found"
# # # #         }

# # # #     # ---------------------------------------------------------
# # # #     # Build assignment result
# # # #     # ---------------------------------------------------------

# # # #     assignment = {}

# # # #     for vehicle_id in range(num_vehicles):

# # # #         index = routing.Start(vehicle_id)

# # # #         route = []

# # # #         while not routing.IsEnd(index):

# # # #             node = manager.IndexToNode(index)

# # # #             if node != 0:
# # # #                 route.append(
# # # #                     bookings[node - 1]["id"]
# # # #                 )

# # # #             index = solution.Value(
# # # #                 routing.NextVar(index)
# # # #             )

# # # #         if route:
# # # #             assignment[
# # # #                 f"phlebo_{phlebos[vehicle_id]['id']}"
# # # #             ] = route

# # # #     # ---------------------------------------------------------
# # # #     # Return routing information
# # # #     # ---------------------------------------------------------

# # # #     return assignment

# # # import math
# # # import time

# # # from ortools.constraint_solver import (
# # #     pywrapcp,
# # #     routing_enums_pb2,
# # # )

# # # from .data_prep import get_optimization_data
# # # from .routing import get_osrm_time_matrix

# # # def optimize_routes(
# # #     lab_id,
# # #     dispatch_date,
# # #     available_phlebo_ids=None,
# # # ):
# # #     data = get_optimization_data(
# # #         # lab_id,
# # #         # dispatch_date,
# # #         # available_phlebo_ids,
# # #         lab_id=lab_id,
# # #         dispatch_date=dispatch_date,
# # #         available_phlebo_ids=available_phlebo_ids,
# # #     )

# # #     if "error" in data:
# # #         return data

# # #     bookings = data["bookings"]
# # #     phlebos = data["phlebotomists"]
# # #     depot = data["lab"]

# # #     if not bookings:
# # #         return {
# # #             "error": "No bookings available"
# # #         }

# # #     if not phlebos:
# # #         return {
# # #             "error": "No phlebotomists available"
# # #         }

# # #     locations = [depot] + bookings

# # #     # ---------------------------------------------------------
# # #     # OSRM
# # #     # ---------------------------------------------------------

# # #     try:
# # #         routing_matrix = get_osrm_time_matrix(
# # #             locations
# # #         )

# # #         routing_provider = "OSRM"

# # #     except Exception as exc:
# # #         print(
# # #             f"WARNING: OSRM unavailable: {exc}"
# # #         )

# # #         routing_matrix = create_distance_matrix(
# # #             locations
# # #         )

# # #         routing_provider = "HAVERSINE"

# # #     print(
# # #         f"Routing provider: {routing_provider}"
# # #     )

# # #     # ---------------------------------------------------------
# # #     # OR-TOOLS
# # #     # ---------------------------------------------------------

# # #     num_vehicles = len(phlebos)

# # #     vehicle_capacities = [
# # #         p["max_tasks"]
# # #         for p in phlebos
# # #     ]

# # #     manager = pywrapcp.RoutingIndexManager(
# # #         len(routing_matrix),
# # #         num_vehicles,
# # #         0,
# # #     )

# # #     routing = pywrapcp.RoutingModel(
# # #         manager
# # #     )

# # #     def routing_callback(
# # #         from_index,
# # #         to_index,
# # #     ):
# # #         from_node = manager.IndexToNode(
# # #             from_index
# # #         )

# # #         to_node = manager.IndexToNode(
# # #             to_index
# # #         )

# # #         return int(
# # #             routing_matrix[
# # #                 from_node
# # #             ][
# # #                 to_node
# # #             ]
# # #         )

# # #     transit_callback_index = (
# # #         routing.RegisterTransitCallback(
# # #             routing_callback
# # #         )
# # #     )

# # #     routing.SetArcCostEvaluatorOfAllVehicles(
# # #         transit_callback_index
# # #     )

# # #     # ---------------------------------------------------------
# # #     # CAPACITY
# # #     # ---------------------------------------------------------

# # #     def demand_callback(from_index):
# # #         node = manager.IndexToNode(
# # #             from_index
# # #         )

# # #         return 0 if node == 0 else 1

# # #     demand_callback_index = (
# # #         routing.RegisterUnaryTransitCallback(
# # #             demand_callback
# # #         )
# # #     )

# # #     routing.AddDimensionWithVehicleCapacity(
# # #         demand_callback_index,
# # #         0,
# # #         vehicle_capacities,
# # #         True,
# # #         "Capacity",
# # #     )

# # #     # ---------------------------------------------------------
# # #     # SOLVER
# # #     # ---------------------------------------------------------

# # #     search_params = (
# # #         pywrapcp.DefaultRoutingSearchParameters()
# # #     )

# # #     search_params.first_solution_strategy = (
# # #         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
# # #     )

# # #     solution = routing.SolveWithParameters(
# # #         search_params
# # #     )

# # #     if not solution:
# # #         return {
# # #             "error": "No solution found"
# # #         }

# # #     # ---------------------------------------------------------
# # #     # BUILD RESULT
# # #     # ---------------------------------------------------------

# # #     assignment = {}

# # #     for vehicle_id in range(num_vehicles):

# # #         index = routing.Start(
# # #             vehicle_id
# # #         )

# # #         route = []

# # #         while not routing.IsEnd(index):

# # #             node = manager.IndexToNode(
# # #                 index
# # #             )

# # #             if node != 0:
# # #                 route.append(
# # #                     bookings[node - 1]["id"]
# # #                 )

# # #             index = solution.Value(
# # #                 routing.NextVar(index)
# # #             )

# # #         if route:
# # #             assignment[
# # #                 f"phlebo_{phlebos[vehicle_id]['id']}"
# # #             ] = route

# # #     return assignment

# # # THIS WAS WORKING FINE WITH ONE LAB

# # import math
# # import time

# # from ortools.constraint_solver import (
# #     pywrapcp,
# #     routing_enums_pb2,
# # )

# # from .data_prep import get_optimization_data
# # from .routing import get_osrm_time_matrix


# # def haversine(lat1, lon1, lat2, lon2):
# #     R = 6371

# #     phi1 = math.radians(lat1)
# #     phi2 = math.radians(lat2)

# #     dphi = math.radians(lat2 - lat1)
# #     dlambda = math.radians(lon2 - lon1)

# #     a = (
# #         math.sin(dphi / 2) ** 2
# #         + math.cos(phi1)
# #         * math.cos(phi2)
# #         * math.sin(dlambda / 2) ** 2
# #     )

# #     return R * 2 * math.atan2(
# #         math.sqrt(a),
# #         math.sqrt(1 - a),
# #     )


# # def create_distance_matrix(locations):
# #     size = len(locations)
# #     matrix = []

# #     for i in range(size):
# #         row = []

# #         for j in range(size):

# #             if i == j:
# #                 row.append(0)

# #             else:
# #                 distance = haversine(
# #                     locations[i]["lat"],
# #                     locations[i]["lng"],
# #                     locations[j]["lat"],
# #                     locations[j]["lng"],
# #                 )

# #                 # metres
# #                 row.append(
# #                     int(distance * 1000)
# #                 )

# #         matrix.append(row)

# #     return matrix


# # def optimize_routes(
# #     lab_id,
# #     dispatch_date,
# #     available_phlebo_ids=None,
# # ):

# #     # ---------------------------------------------------------
# #     # TOTAL TIMER
# #     # ---------------------------------------------------------

# #     total_start = time.perf_counter()

# #     # ---------------------------------------------------------
# #     # DATA PREPARATION
# #     # ---------------------------------------------------------

# #     data = get_optimization_data(
# #         lab_id=lab_id,
# #         dispatch_date=dispatch_date,
# #         available_phlebo_ids=available_phlebo_ids,
# #     )

# #     if "error" in data:
# #         return data

# #     bookings = data["bookings"]
# #     phlebos = data["phlebotomists"]
# #     depot = data["lab"]

# #     if not bookings:
# #         return {
# #             "error": "No bookings available"
# #         }

# #     if not phlebos:
# #         return {
# #             "error": "No phlebotomists available"
# #         }

# #     # ---------------------------------------------------------
# #     # LOCATIONS
# #     # ---------------------------------------------------------

# #     locations = [depot] + bookings

# #     print(
# #         f"Optimization: "
# #         f"{len(bookings)} bookings, "
# #         f"{len(phlebos)} phlebotomists, "
# #         f"{len(locations)} locations"
# #     )

# #     # ---------------------------------------------------------
# #     # OSRM
# #     # ---------------------------------------------------------

# #     osrm_start = time.perf_counter()

# #     try:

# #         routing_matrix = get_osrm_time_matrix(
# #             locations
# #         )

# #         routing_provider = "OSRM"

# #     except Exception as exc:

# #         print(
# #             f"WARNING: OSRM unavailable: {exc}"
# #         )

# #         routing_matrix = create_distance_matrix(
# #             locations
# #         )

# #         routing_provider = "HAVERSINE"

# #     osrm_time = (
# #         time.perf_counter()
# #         - osrm_start
# #     )

# #     print(
# #         f"Routing provider: {routing_provider}"
# #     )

# #     print(
# #         f"OSRM/routing matrix time: "
# #         f"{osrm_time:.3f} seconds"
# #     )

# #     # ---------------------------------------------------------
# #     # OR-TOOLS
# #     # ---------------------------------------------------------

# #     num_vehicles = len(phlebos)

# #     vehicle_capacities = [
# #         p["max_tasks"]
# #         for p in phlebos
# #     ]

# #     manager = pywrapcp.RoutingIndexManager(
# #         len(routing_matrix),
# #         num_vehicles,
# #         0,
# #     )

# #     routing = pywrapcp.RoutingModel(
# #         manager
# #     )

# #     # ---------------------------------------------------------
# #     # ROUTING CALLBACK
# #     # ---------------------------------------------------------

# #     def routing_callback(
# #         from_index,
# #         to_index,
# #     ):

# #         from_node = manager.IndexToNode(
# #             from_index
# #         )

# #         to_node = manager.IndexToNode(
# #             to_index
# #         )

# #         return int(
# #             routing_matrix[
# #                 from_node
# #             ][
# #                 to_node
# #             ]
# #         )

# #     transit_callback_index = (
# #         routing.RegisterTransitCallback(
# #             routing_callback
# #         )
# #     )

# #     routing.SetArcCostEvaluatorOfAllVehicles(
# #         transit_callback_index
# #     )

# #     # ---------------------------------------------------------
# #     # CAPACITY
# #     # ---------------------------------------------------------

# #     def demand_callback(from_index):

# #         node = manager.IndexToNode(
# #             from_index
# #         )

# #         return 0 if node == 0 else 1

# #     demand_callback_index = (
# #         routing.RegisterUnaryTransitCallback(
# #             demand_callback
# #         )
# #     )

# #     routing.AddDimensionWithVehicleCapacity(
# #         demand_callback_index,
# #         0,
# #         vehicle_capacities,
# #         True,
# #         "Capacity",
# #     )

# #     # ---------------------------------------------------------
# #     # SOLVER PARAMETERS
# #     # ---------------------------------------------------------

# #     search_params = (
# #         pywrapcp.DefaultRoutingSearchParameters()
# #     )

# #     search_params.first_solution_strategy = (
# #         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
# #     )

# #     # ---------------------------------------------------------
# #     # OR-TOOLS TIMER
# #     # ---------------------------------------------------------

# #     solver_start = time.perf_counter()

# #     solution = routing.SolveWithParameters(
# #         search_params
# #     )

# #     solver_time = (
# #         time.perf_counter()
# #         - solver_start
# #     )

# #     print(
# #         f"OR-Tools solve time: "
# #         f"{solver_time:.3f} seconds"
# #     )

# #     # ---------------------------------------------------------
# #     # NO SOLUTION
# #     # ---------------------------------------------------------

# #     if not solution:

# #         total_time = (
# #             time.perf_counter()
# #             - total_start
# #         )

# #         print(
# #             f"Total optimization time: "
# #             f"{total_time:.3f} seconds"
# #         )

# #         return {
# #             "error": "No solution found"
# #         }

# #     # ---------------------------------------------------------
# #     # BUILD RESULT
# #     # ---------------------------------------------------------

# #     assignment = {}

# #     for vehicle_id in range(
# #         num_vehicles
# #     ):

# #         index = routing.Start(
# #             vehicle_id
# #         )

# #         route = []

# #         while not routing.IsEnd(index):

# #             node = manager.IndexToNode(
# #                 index
# #             )

# #             if node != 0:

# #                 route.append(
# #                     bookings[
# #                         node - 1
# #                     ]["id"]
# #                 )

# #             index = solution.Value(
# #                 routing.NextVar(index)
# #             )

# #         if route:

# #             assignment[
# #                 f"phlebo_{phlebos[vehicle_id]['id']}"
# #             ] = route

# #     # ---------------------------------------------------------
# #     # TOTAL TIME
# #     # ---------------------------------------------------------

# #     total_time = (
# #         time.perf_counter()
# #         - total_start
# #     )

# #     print(
# #         f"Total optimization time: "
# #         f"{total_time:.3f} seconds"
# #     )

# #     return assignment

# # import time
# # TRAVEL_TIME_MULTIPLIER = 1.5

# # from ortools.constraint_solver import (
# #     pywrapcp,
# #     routing_enums_pb2,
# # )

# # from .data_prep import get_optimization_data
# # from .routing import get_osrm_time_matrix


# # def optimize_routes(
# #     lab_id,
# #     dispatch_date,
# #     available_phlebo_ids=None,
# # ):

# #     total_start = time.perf_counter()

# #     # ---------------------------------------------------------
# #     # DATA
# #     # ---------------------------------------------------------

# #     data = get_optimization_data(
# #         lab_id=lab_id,
# #         dispatch_date=dispatch_date,
# #         available_phlebo_ids=available_phlebo_ids,
# #     )

# #     if "error" in data:
# #         return data

# #     bookings = data["bookings"]
# #     phlebos = data["phlebotomists"]
# #     lab = data["lab"]

# #     if not bookings:
# #         return {
# #             "error": "No bookings available"
# #         }

# #     if not phlebos:
# #         return {
# #             "error": "No phlebotomists available"
# #         }

# #     # ---------------------------------------------------------
# #     # LOCATIONS
# #     #
# #     # HOME 1
# #     # HOME 2
# #     # ...
# #     # BOOKINGS
# #     # ...
# #     # LAB
# #     # ---------------------------------------------------------

# #     home_locations = [
# #         {
# #             "lat": p["home_lat"],
# #             "lng": p["home_lng"],
# #         }
# #         for p in phlebos
# #     ]

# #     booking_locations = [
# #         {
# #             "lat": b["lat"],
# #             "lng": b["lng"],
# #         }
# #         for b in bookings
# #     ]

# #     lab_location = {
# #         "lat": lab["lat"],
# #         "lng": lab["lng"],
# #     }

# #     locations = (
# #         home_locations
# #         + booking_locations
# #         + [lab_location]
# #     )

# #     num_phlebos = len(phlebos)
# #     num_bookings = len(bookings)

# #     lab_index = len(locations) - 1

# #     print(
# #         f"Optimization: "
# #         f"{num_bookings} bookings, "
# #         f"{num_phlebos} phlebotomists, "
# #         f"{len(locations)} locations"
# #     )

# #     # ---------------------------------------------------------
# #     # OSRM
# #     # ---------------------------------------------------------

# #     osrm_start = time.perf_counter()

# #     routing_matrix = get_osrm_time_matrix(
# #         locations
# #     )

# #     routing_provider = "OSRM"

# #     osrm_time = (
# #         time.perf_counter()
# #         - osrm_start
# #     )

# #     print(
# #         f"Routing provider: {routing_provider}"
# #     )

# #     print(
# #         f"OSRM/routing matrix time: "
# #         f"{osrm_time:.3f} seconds"
# #     )

# #     # ---------------------------------------------------------
# #     # OR-TOOLS START / END NODES
# #     #
# #     # Vehicle 0:
# #     #     home node 0
# #     #     → ...
# #     #     → lab
# #     #
# #     # Vehicle 1:
# #     #     home node 1
# #     #     → ...
# #     #     → lab
# #     # ---------------------------------------------------------

# #     starts = list(
# #         range(num_phlebos)
# #     )

# #     ends = [
# #         lab_index
# #         for _ in range(num_phlebos)
# #     ]

# #     manager = pywrapcp.RoutingIndexManager(
# #         len(locations),
# #         num_phlebos,
# #         starts,
# #         ends,
# #     )

# #     routing = pywrapcp.RoutingModel(
# #         manager
# #     )

# #     # ---------------------------------------------------------
# #     # TRAVEL TIME CALLBACK
# #     # ---------------------------------------------------------

# #     # def routing_callback(
# #     #     from_index,
# #     #     to_index,
# #     # ):

# #     #     from_node = manager.IndexToNode(
# #     #         from_index
# #     #     )

# #     #     to_node = manager.IndexToNode(
# #     #         to_index
# #     #     )

# #     #     return int(
# #     #         routing_matrix[
# #     #             from_node
# #     #         ][
# #     #             to_node
# #     #         ]
# #     #     )
# #     def routing_callback(
# #     from_index,
# #     to_index,
# #     ):

# #         from_node = manager.IndexToNode(
# #             from_index
# #         )

# #         to_node = manager.IndexToNode(
# #             to_index
# #         )

# #         osrm_time = routing_matrix[
# #             from_node
# #         ][
# #             to_node
# #         ]

# #         planned_time = (
# #             osrm_time * TRAVEL_TIME_MULTIPLIER
# #         )

# #         # Add collection/service time
# #         # when destination is a booking
# #         if (
# #             to_node >= num_phlebos
# #             and to_node < lab_index
# #         ):
# #             booking_index = (
# #                 to_node - num_phlebos
# #             )

# #             collection_time = (
# #                 bookings[booking_index]["duration"] * 60
# #             )
# #         else:
# #             collection_time = 0

# #         return int(
# #             planned_time + collection_time
# #         )

# #     transit_callback_index = (
# #         routing.RegisterTransitCallback(
# #             routing_callback
# #         )
# #     )

# #     routing.SetArcCostEvaluatorOfAllVehicles(
# #         transit_callback_index
# #     )

# #     # ---------------------------------------------------------
# #     # CAPACITY
# #     # ---------------------------------------------------------

# #     def demand_callback(
# #         from_index
# #     ):

# #         node = manager.IndexToNode(
# #             from_index
# #         )

# #         # Home nodes and lab have zero demand.
# #         #
# #         # Booking nodes have demand = 1.
# #         #
# #         if (
# #             node < num_phlebos
# #             or node == lab_index
# #         ):
# #             return 0

# #         return 1

# #     demand_callback_index = (
# #         routing.RegisterUnaryTransitCallback(
# #             demand_callback
# #         )
# #     )

# #     vehicle_capacities = [
# #         p["max_tasks"]
# #         for p in phlebos
# #     ]

# #     routing.AddDimensionWithVehicleCapacity(
# #         demand_callback_index,
# #         0,
# #         vehicle_capacities,
# #         True,
# #         "Capacity",
# #     )

# #     # ---------------------------------------------------------
# #     # SEARCH
# #     # ---------------------------------------------------------

# #     search_params = (
# #         pywrapcp.DefaultRoutingSearchParameters()
# #     )

# #     search_params.first_solution_strategy = (
# #         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
# #     )

# #     # ---------------------------------------------------------
# #     # SOLVE
# #     # ---------------------------------------------------------

# #     solver_start = time.perf_counter()

# #     solution = routing.SolveWithParameters(
# #         search_params
# #     )

# #     solver_time = (
# #         time.perf_counter()
# #         - solver_start
# #     )

# #     print(
# #         f"OR-Tools solve time: "
# #         f"{solver_time:.3f} seconds"
# #     )

# #     if not solution:

# #         total_time = (
# #             time.perf_counter()
# #             - total_start
# #         )

# #         print(
# #             f"Total optimization time: "
# #             f"{total_time:.3f} seconds"
# #         )

# #         return {
# #             "error": "No solution found"
# #         }

# #     # # ---------------------------------------------------------
# #     # # BUILD ROUTES
# #     # # ---------------------------------------------------------

# #     # assignment = {}

# #     # for vehicle_id in range(
# #     #     num_phlebos
# #     # ):

# #     #     index = routing.Start(
# #     #         vehicle_id
# #     #     )

# #     #     route = []

# #     #     while not routing.IsEnd(index):

# #     #         node = manager.IndexToNode(
# #     #             index
# #     #         )

# #     #         # Booking nodes begin after
# #     #         # all phlebotomist home nodes.
# #     #         if (
# #     #             node >= num_phlebos
# #     #             and node < lab_index
# #     #         ):

# #     #             booking_index = (
# #     #                 node - num_phlebos
# #     #             )

# #     #             route.append(
# #     #                 bookings[
# #     #                     booking_index
# #     #                 ]["id"]
# #     #             )

# #     #         index = solution.Value(
# #     #             routing.NextVar(index)
# #     #         )

# #     #     if route:

# #     #         assignment[
# #     #             f"phlebo_{phlebos[vehicle_id]['id']}"
# #     #         ] = route

# #         # ---------------------------------------------------------
# # # BUILD ROUTES + WORKLOAD REPORT
# # # ---------------------------------------------------------

# #     assignment = {}

# #     for vehicle_id in range(num_phlebos):

# #         index = routing.Start(vehicle_id)

# #         route = []

# #         travel_seconds = 0
# #         collection_seconds = 0

# #         while not routing.IsEnd(index):

# #             next_index = solution.Value(
# #                 routing.NextVar(index)
# #             )

# #             from_node = manager.IndexToNode(index)
# #             to_node = manager.IndexToNode(next_index)

# #             # -------------------------------------------------
# #             # TRAVEL TIME
# #             # OSRM × ViO multiplier
# #             # -------------------------------------------------

# #             osrm_seconds = routing_matrix[
# #                 from_node
# #             ][
# #                 to_node
# #             ]

# #             travel_seconds += (
# #                 osrm_seconds * TRAVEL_TIME_MULTIPLIER
# #             )

# #             # -------------------------------------------------
# #             # COLLECTION
# #             # -------------------------------------------------

# #             if (
# #                 to_node >= num_phlebos
# #                 and to_node < lab_index
# #             ):

# #                 booking_index = (
# #                     to_node - num_phlebos
# #                 )

# #                 collection_seconds += (
# #                     bookings[booking_index]["duration"]
# #                     * 60
# #                 )

# #                 route.append(
# #                     bookings[booking_index]["id"]
# #                 )

# #             index = next_index

# #         # -----------------------------------------------------
# #         # WORKLOAD
# #         # -----------------------------------------------------

# #         travel_minutes = (
# #             travel_seconds / 60
# #         )

# #         collection_minutes = (
# #             collection_seconds / 60
# #         )

# #         total_workload_minutes = (
# #             travel_minutes
# #             + collection_minutes
# #         )

# #         print(
# #             f"Phlebo {phlebos[vehicle_id]['id']}: "
# #             f"{len(route)} collections | "
# #             f"Travel: {travel_minutes:.1f} min | "
# #             f"Collection: {collection_minutes:.1f} min | "
# #             f"Workload: {total_workload_minutes:.1f} min"
# #         )

# #         # -----------------------------------------------------
# #         # ASSIGNMENT
# #         # -----------------------------------------------------

# #         if route:

# #             assignment[
# #                 f"phlebo_{phlebos[vehicle_id]['id']}"
# #             ] = route
# #     # ---------------------------------------------------------
# #     # TOTAL
# #     # ---------------------------------------------------------

# #     total_time = (
# #         time.perf_counter()
# #         - total_start
# #     )

# #     print(
# #         f"Total optimization time: "
# #         f"{total_time:.3f} seconds"
# #     )

# #     return assignment

# # WITH FASTING OPTIMIZATION.. ABOVE WITHOUT FASTING

# import time
# from datetime import datetime, date, time as dt_time

# TRAVEL_TIME_MULTIPLIER = 1.5

# from ortools.constraint_solver import (
#     pywrapcp,
#     routing_enums_pb2,
# )

# from .data_prep import get_optimization_data
# from .routing import get_osrm_time_matrix


# def time_to_seconds(value):
#     """
#     Convert datetime.time into seconds from midnight.
#     """

#     if isinstance(value, dt_time):
#         return (
#             value.hour * 3600
#             + value.minute * 60
#             + value.second
#         )

#     return int(value)


# def optimize_routes(
#     lab_id,
#     dispatch_date,
#     available_phlebo_ids=None,
# ):

#     total_start = time.perf_counter()

#     # ---------------------------------------------------------
#     # DATA
#     # ---------------------------------------------------------

#     data = get_optimization_data(
#         lab_id=lab_id,
#         dispatch_date=dispatch_date,
#         available_phlebo_ids=available_phlebo_ids,
#     )

#     if "error" in data:
#         return data

#     bookings = data["bookings"]
#     phlebos = data["phlebotomists"]
#     lab = data["lab"]

#     if not bookings:
#         return {
#             "error": "No bookings available"
#         }

#     if not phlebos:
#         return {
#             "error": "No phlebotomists available"
#         }

#     # ---------------------------------------------------------
#     # LAB TIME SETTINGS
#     # ---------------------------------------------------------

#     dispatch_start_time = lab.get(
#         "dispatch_start_time"
#     )

#     fasting_latest_time = lab.get(
#         "fasting_latest_time"
#     )

#     if dispatch_start_time is None:
#         return {
#             "error": (
#                 "Lab dispatch start time is not configured."
#             )
#         }

#     dispatch_start_seconds = time_to_seconds(
#         dispatch_start_time
#     )

#     fasting_latest_seconds = None

#     if fasting_latest_time is not None:
#         fasting_latest_seconds = time_to_seconds(
#             fasting_latest_time
#         )

#         if fasting_latest_seconds <= dispatch_start_seconds:
#             return {
#                 "error": (
#                     "Fasting latest time must be "
#                     "after dispatch start time."
#                 )
#             }

#     # ---------------------------------------------------------
#     # FASTING PREFERENCE
#     #
#     # Fasting collection must happen no later than the
#     # lab-configured cutoff.
#     #
#     # Within that window, we prefer an earlier collection.
#     #
#     # We use the midpoint of the fasting window as the
#     # soft-preference target.
#     # ---------------------------------------------------------

#     fasting_preferred_seconds = None

#     if fasting_latest_seconds is not None:

#         fasting_window = (
#             fasting_latest_seconds
#             - dispatch_start_seconds
#         )

#         fasting_preferred_seconds = (
#             dispatch_start_seconds
#             + fasting_window // 2
#         )

#     # ---------------------------------------------------------
#     # LOCATIONS
#     #
#     # HOME 1
#     # HOME 2
#     # ...
#     # BOOKINGS
#     # ...
#     # LAB
#     # ---------------------------------------------------------

#     home_locations = [
#         {
#             "lat": p["home_lat"],
#             "lng": p["home_lng"],
#         }
#         for p in phlebos
#     ]

#     booking_locations = [
#         {
#             "lat": b["lat"],
#             "lng": b["lng"],
#         }
#         for b in bookings
#     ]

#     lab_location = {
#         "lat": lab["lat"],
#         "lng": lab["lng"],
#     }

#     locations = (
#         home_locations
#         + booking_locations
#         + [lab_location]
#     )

#     num_phlebos = len(phlebos)
#     num_bookings = len(bookings)

#     lab_index = len(locations) - 1

#     print(
#         f"Optimization: "
#         f"{num_bookings} bookings, "
#         f"{num_phlebos} phlebotomists, "
#         f"{len(locations)} locations"
#     )

#     # ---------------------------------------------------------
#     # OSRM
#     # ---------------------------------------------------------

#     osrm_start = time.perf_counter()

#     routing_matrix = get_osrm_time_matrix(
#         locations
#     )

#     routing_provider = "OSRM"

#     osrm_time = (
#         time.perf_counter()
#         - osrm_start
#     )

#     print(
#         f"Routing provider: {routing_provider}"
#     )

#     print(
#         f"OSRM/routing matrix time: "
#         f"{osrm_time:.3f} seconds"
#     )

#     # ---------------------------------------------------------
#     # OR-TOOLS START / END NODES
#     # ---------------------------------------------------------

#     starts = list(
#         range(num_phlebos)
#     )

#     ends = [
#         lab_index
#         for _ in range(num_phlebos)
#     ]

#     manager = pywrapcp.RoutingIndexManager(
#         len(locations),
#         num_phlebos,
#         starts,
#         ends,
#     )

#     routing = pywrapcp.RoutingModel(
#         manager
#     )

#     # ---------------------------------------------------------
#     # TRAVEL + SERVICE TIME CALLBACK
#     # ---------------------------------------------------------

#     def routing_callback(
#         from_index,
#         to_index,
#     ):

#         from_node = manager.IndexToNode(
#             from_index
#         )

#         to_node = manager.IndexToNode(
#             to_index
#         )

#         osrm_time = routing_matrix[
#             from_node
#         ][
#             to_node
#         ]

#         planned_time = (
#             osrm_time
#             * TRAVEL_TIME_MULTIPLIER
#         )

#         # -----------------------------------------------------
#         # COLLECTION SERVICE TIME
#         # -----------------------------------------------------

#         if (
#             to_node >= num_phlebos
#             and to_node < lab_index
#         ):

#             booking_index = (
#                 to_node - num_phlebos
#             )

#             collection_time = (
#                 bookings[booking_index]["duration"]
#                 * 60
#             )

#         else:

#             collection_time = 0

#         return int(
#             planned_time
#             + collection_time
#         )

#     transit_callback_index = (
#         routing.RegisterTransitCallback(
#             routing_callback
#         )
#     )

#     routing.SetArcCostEvaluatorOfAllVehicles(
#         transit_callback_index
#     )

#     # ---------------------------------------------------------
#     # CAPACITY
#     # ---------------------------------------------------------

#     def demand_callback(
#         from_index
#     ):

#         node = manager.IndexToNode(
#             from_index
#         )

#         # Home nodes and lab have zero demand.
#         #
#         # Booking nodes have demand = 1.
#         #

#         if (
#             node < num_phlebos
#             or node == lab_index
#         ):
#             return 0

#         return 1

#     demand_callback_index = (
#         routing.RegisterUnaryTransitCallback(
#             demand_callback
#         )
#     )

#     vehicle_capacities = [
#         p["max_tasks"]
#         for p in phlebos
#     ]

#     routing.AddDimensionWithVehicleCapacity(
#         demand_callback_index,
#         0,
#         vehicle_capacities,
#         True,
#         "Capacity",
#     )

#     # ---------------------------------------------------------
#     # TIME DIMENSION
#     # ---------------------------------------------------------

#     #
#     # The transit callback already contains:
#     #
#     # OSRM travel × 1.5
#     # +
#     # collection duration
#     #
#     # Therefore the Time dimension automatically tracks:
#     #
#     # arrival + collection/service + travel
#     #

#     max_route_seconds = (
#         24 * 60 * 60
#     )

#     routing.AddDimension(
#         transit_callback_index,
#         max_route_seconds,       # waiting/slack
#         max_route_seconds,       # maximum route duration
#         False,                   # don't force start to zero
#         "Time",
#     )

#     time_dimension = (
#         routing.GetDimensionOrDie(
#             "Time"
#         )
#     )

#     # ---------------------------------------------------------
#     # START TIME
#     # ---------------------------------------------------------

#     for vehicle_id in range(
#         num_phlebos
#     ):

#         start_index = routing.Start(
#             vehicle_id
#         )

#         time_dimension.CumulVar(
#             start_index
#         ).SetValue(
#             dispatch_start_seconds
#         )

#     # ---------------------------------------------------------
#     # FASTING CONSTRAINTS
#     # ---------------------------------------------------------

#     if fasting_latest_seconds is not None:

#         for booking_index, booking in enumerate(
#             bookings
#         ):

#             if not booking.get(
#                 "requires_fasting",
#                 False
#             ):
#                 continue

#             node = (
#                 num_phlebos
#                 + booking_index
#             )

#             index = manager.NodeToIndex(
#                 node
#             )

#             # -------------------------------------------------
#             # HARD CONSTRAINT
#             #
#             # Fasting collection must START no later than
#             # the lab-configured fasting cutoff.
#             # -------------------------------------------------

#             time_dimension.CumulVar(
#                 index
#             ).SetRange(
#                 dispatch_start_seconds,
#                 fasting_latest_seconds,
#             )

#             # -------------------------------------------------
#             # SOFT PREFERENCE
#             #
#             # Prefer fasting collections around the midpoint
#             # of the fasting window.
#             #
#             # The hard cutoff above still applies.
#             #
#             # Penalty = 1 per minute after preferred time.
#             # -------------------------------------------------

#             if fasting_preferred_seconds is not None:

#                 time_dimension.SetCumulVarSoftUpperBound(
#                     index,
#                     fasting_preferred_seconds,
#                     1,
#                 )

#     # ---------------------------------------------------------
#     # SEARCH
#     # ---------------------------------------------------------

#     search_params = (
#         pywrapcp.DefaultRoutingSearchParameters()
#     )

#     search_params.first_solution_strategy = (
#         routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
#     )

#     # ---------------------------------------------------------
#     # SOLVE
#     # ---------------------------------------------------------

#     solver_start = time.perf_counter()

#     solution = routing.SolveWithParameters(
#         search_params
#     )

#     solver_time = (
#         time.perf_counter()
#         - solver_start
#     )

#     print(
#         f"OR-Tools solve time: "
#         f"{solver_time:.3f} seconds"
#     )

#     if not solution:

#         total_time = (
#             time.perf_counter()
#             - total_start
#         )

#         print(
#             f"Total optimization time: "
#             f"{total_time:.3f} seconds"
#         )

#         return {
#             "error": (
#                 "No feasible solution found. "
#                 "Check fasting window, "
#                 "phlebotomist capacity, "
#                 "and available bookings."
#             )
#         }

#     # ---------------------------------------------------------
#     # BUILD ROUTES + WORKLOAD REPORT
#     # ---------------------------------------------------------

#     assignment = {}

#     for vehicle_id in range(
#         num_phlebos
#     ):

#         index = routing.Start(
#             vehicle_id
#         )

#         route = []

#         travel_seconds = 0
#         collection_seconds = 0

#         while not routing.IsEnd(index):

#             next_index = solution.Value(
#                 routing.NextVar(index)
#             )

#             from_node = manager.IndexToNode(
#                 index
#             )

#             to_node = manager.IndexToNode(
#                 next_index
#             )
#             # -------------------------------------------------
#             # PLANNED COLLECTION TIME
#             # -------------------------------------------------

#             if (
#                 to_node >= num_phlebos
#                 and to_node < lab_index
#             ):

#                 booking_index = (
#                     to_node - num_phlebos
#                 )

#                 planned_seconds = solution.Value(
#                     time_dimension.CumulVar(
#                         next_index
#                     )
#                 )

#                 hours = planned_seconds // 3600

#                 minutes = (
#                     planned_seconds % 3600
#                 ) // 60

#                 print(
#                     f"  Collection "
#                     f"{bookings[booking_index]['id']} "
#                     f"| {hours:02d}:{minutes:02d} "
#                     f"| Fasting: "
#                     f"{bookings[booking_index]['requires_fasting']}"
#                 )

#             # -------------------------------------------------
#             # TRAVEL TIME
#             # OSRM × ViO multiplier
#             # -------------------------------------------------

#             osrm_seconds = routing_matrix[
#                 from_node
#             ][
#                 to_node
#             ]

#             travel_seconds += (
#                 osrm_seconds
#                 * TRAVEL_TIME_MULTIPLIER
#             )

#             # -------------------------------------------------
#             # COLLECTION
#             # -------------------------------------------------

#             if (
#                 to_node >= num_phlebos
#                 and to_node < lab_index
#             ):

#                 booking_index = (
#                     to_node - num_phlebos
#                 )

#                 collection_seconds += (
#                     bookings[booking_index]["duration"]
#                     * 60
#                 )

#                 route.append(
#                     bookings[booking_index]["id"]
#                 )

#             index = next_index

#         # -----------------------------------------------------
#         # WORKLOAD
#         # -----------------------------------------------------

#         travel_minutes = (
#             travel_seconds / 60
#         )

#         collection_minutes = (
#             collection_seconds / 60
#         )

#         total_workload_minutes = (
#             travel_minutes
#             + collection_minutes
#         )

#         print(
#             f"Phlebo "
#             f"{phlebos[vehicle_id]['id']}: "
#             f"{len(route)} collections | "
#             f"Travel: "
#             f"{travel_minutes:.1f} min | "
#             f"Collection: "
#             f"{collection_minutes:.1f} min | "
#             f"Workload: "
#             f"{total_workload_minutes:.1f} min"
#         )

#         # -----------------------------------------------------
#         # ASSIGNMENT
#         # -----------------------------------------------------

#         if route:

#             assignment[
#                 f"phlebo_{phlebos[vehicle_id]['id']}"
#             ] = route

#     # ---------------------------------------------------------
#     # TOTAL
#     # ---------------------------------------------------------

#     total_time = (
#         time.perf_counter()
#         - total_start
#     )

#     print(
#         f"Total optimization time: "
#         f"{total_time:.3f} seconds"
#     )

#     return assignment

# NEW OPTIMZER AFTER HOSTING

import time
from datetime import time as dt_time

from ortools.constraint_solver import (
    pywrapcp,
    routing_enums_pb2,
)

from .data_prep import get_optimization_data
from .routing import get_osrm_time_matrix


# ============================================================
# ViO PLANNING SETTINGS
# ============================================================

TRAVEL_TIME_MULTIPLIER = 1.5

# Maximum time from START of first collection
# until return to the laboratory.
MAX_SPECIMEN_RETURN_SECONDS = 2 * 60 * 60

# Used to encourage OR-Tools to distribute work
# instead of loading one phlebotomist unnecessarily.
WORKLOAD_BALANCE_COEFFICIENT = 100

# Allow OR-Tools enough time to improve the initial solution.
SOLVER_TIME_LIMIT_SECONDS = 10


def time_to_seconds(value):
    """
    Convert datetime.time into seconds from midnight.
    """

    if isinstance(value, dt_time):
        return (
            value.hour * 3600
            + value.minute * 60
            + value.second
        )

    return int(value)


def format_time(seconds):
    """
    Convert seconds from midnight to HH:MM.
    """

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    return f"{hours:02d}:{minutes:02d}"


def optimize_routes(
    lab_id,
    dispatch_date,
    available_phlebo_ids=None,
):
    """
    Optimise diagnostic home collection routes.

    Operational constraints:

    1. Every booking is assigned to one phlebotomist.
    2. Each phlebotomist has a maximum task capacity.
    3. Each collection has a service duration.
    4. Fasting collections must happen before the fasting cutoff.
    5. Routes begin at the phlebotomist's home.
    6. Routes end at the laboratory.
    7. Specimen return must happen within 2 hours of the
       FIRST collection beginning.
    8. Workload is balanced where possible.
    """

    total_start = time.perf_counter()

    # =========================================================
    # DATA
    # =========================================================

    data = get_optimization_data(
        lab_id=lab_id,
        dispatch_date=dispatch_date,
        available_phlebo_ids=available_phlebo_ids,
    )

    if "error" in data:
        return data

    bookings = data["bookings"]
    phlebos = data["phlebotomists"]
    lab = data["lab"]

    if not bookings:
        return {
            "error": "No bookings available"
        }

    if not phlebos:
        return {
            "error": "No phlebotomists available"
        }

    # =========================================================
    # LAB TIME SETTINGS
    # =========================================================

    dispatch_start_time = lab.get(
        "dispatch_start_time"
    )

    fasting_latest_time = lab.get(
        "fasting_latest_time"
    )

    if dispatch_start_time is None:
        return {
            "error": (
                "Lab dispatch start time is not configured."
            )
        }

    dispatch_start_seconds = time_to_seconds(
        dispatch_start_time
    )

    fasting_latest_seconds = None

    if fasting_latest_time is not None:

        fasting_latest_seconds = time_to_seconds(
            fasting_latest_time
        )

        if fasting_latest_seconds <= dispatch_start_seconds:
            return {
                "error": (
                    "Fasting latest time must be "
                    "after dispatch start time."
                )
            }

    # =========================================================
    # FASTING PREFERENCE
    # =========================================================

    fasting_preferred_seconds = None

    if fasting_latest_seconds is not None:

        fasting_window = (
            fasting_latest_seconds
            - dispatch_start_seconds
        )

        fasting_preferred_seconds = (
            dispatch_start_seconds
            + fasting_window // 2
        )

    # =========================================================
    # LOCATIONS
    #
    # HOME 1
    # HOME 2
    # ...
    # BOOKING 1
    # BOOKING 2
    # ...
    # LAB
    # =========================================================

    home_locations = [
        {
            "lat": p["home_lat"],
            "lng": p["home_lng"],
        }
        for p in phlebos
    ]

    booking_locations = [
        {
            "lat": b["lat"],
            "lng": b["lng"],
        }
        for b in bookings
    ]

    lab_location = {
        "lat": lab["lat"],
        "lng": lab["lng"],
    }

    locations = (
        home_locations
        + booking_locations
        + [lab_location]
    )

    num_phlebos = len(phlebos)
    num_bookings = len(bookings)

    first_booking_node = num_phlebos
    lab_index = len(locations) - 1

    print()
    print("=" * 60)
    print("VIO ROUTE OPTIMIZATION")
    print("=" * 60)

    print(
        f"Bookings: {num_bookings}"
    )

    print(
        f"Phlebotomists: {num_phlebos}"
    )

    # =========================================================
    # OSRM ROUTING MATRIX
    # =========================================================

    osrm_start = time.perf_counter()

    routing_matrix = get_osrm_time_matrix(
        locations
    )

    osrm_time = (
        time.perf_counter()
        - osrm_start
    )

    print(
        f"Routing matrix time: "
        f"{osrm_time:.3f} seconds"
    )

    # =========================================================
    # ROUTING MODEL
    #
    # Every vehicle:
    #
    # HOME -> COLLECTIONS -> LAB
    # =========================================================

    starts = list(
        range(num_phlebos)
    )

    ends = [
        lab_index
        for _ in range(num_phlebos)
    ]

    manager = pywrapcp.RoutingIndexManager(
        len(locations),
        num_phlebos,
        starts,
        ends,
    )

    routing = pywrapcp.RoutingModel(
        manager
    )

    # =========================================================
    # TRAVEL + SERVICE CALLBACK
    # =========================================================

    def routing_callback(
        from_index,
        to_index,
    ):

        from_node = manager.IndexToNode(
            from_index
        )

        to_node = manager.IndexToNode(
            to_index
        )

        osrm_seconds = routing_matrix[
            from_node
        ][
            to_node
        ]

        travel_seconds = int(
            osrm_seconds
            * TRAVEL_TIME_MULTIPLIER
        )

        service_seconds = 0

        # Service happens when travelling TO a booking.
        #
        # IMPORTANT:
        # The Time dimension cumul value at a booking is the
        # ARRIVAL / START OF COLLECTION time.
        #
        # Its service time is added before travelling onward.
        #

        if (
            first_booking_node <= to_node < lab_index
        ):

            booking_index = (
                to_node - first_booking_node
            )

            service_seconds = (
                bookings[booking_index]["duration"]
                * 60
            )

        return (
            travel_seconds
            + service_seconds
        )

    transit_callback_index = (
        routing.RegisterTransitCallback(
            routing_callback
        )
    )

    routing.SetArcCostEvaluatorOfAllVehicles(
        transit_callback_index
    )

    # =========================================================
    # CAPACITY DIMENSION
    # =========================================================

    def demand_callback(
        from_index
    ):

        node = manager.IndexToNode(
            from_index
        )

        if (
            node < first_booking_node
            or node == lab_index
        ):
            return 0

        return 1

    demand_callback_index = (
        routing.RegisterUnaryTransitCallback(
            demand_callback
        )
    )

    vehicle_capacities = [
        p["max_tasks"]
        for p in phlebos
    ]

    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,
        vehicle_capacities,
        True,
        "Capacity",
    )

    capacity_dimension = (
        routing.GetDimensionOrDie(
            "Capacity"
        )
    )

    # =========================================================
    # TIME DIMENSION
    # =========================================================

    max_day_seconds = 24 * 60 * 60

    routing.AddDimension(
        transit_callback_index,
        max_day_seconds,
        max_day_seconds,
        False,
        "Time",
    )

    time_dimension = (
        routing.GetDimensionOrDie(
            "Time"
        )
    )

    # =========================================================
    # START TIME
    # =========================================================

    for vehicle_id in range(
        num_phlebos
    ):

        start_index = routing.Start(
            vehicle_id
        )

        time_dimension.CumulVar(
            start_index
        ).SetValue(
            dispatch_start_seconds
        )

    # =========================================================
    # FASTING CONSTRAINTS
    # =========================================================

    if fasting_latest_seconds is not None:

        for booking_index, booking in enumerate(
            bookings
        ):

            if not booking.get(
                "requires_fasting",
                False
            ):
                continue

            node = (
                first_booking_node
                + booking_index
            )

            index = manager.NodeToIndex(
                node
            )

            # HARD:
            # Collection must START before cutoff.

            time_dimension.CumulVar(
                index
            ).SetRange(
                dispatch_start_seconds,
                fasting_latest_seconds,
            )

            # SOFT:
            # Prefer earlier fasting collections.

            if fasting_preferred_seconds is not None:

                time_dimension.SetCumulVarSoftUpperBound(
                    index,
                    fasting_preferred_seconds,
                    1,
                )

    # =========================================================
    # 2-HOUR SPECIMEN RETURN CONSTRAINT
    #
    # For every route:
    #
    # time at LAB
    # -
    # time of FIRST COLLECTION
    # <= 120 minutes
    #
    # We use a vehicle-specific "First Collection" state.
    # =========================================================

    #
    # OR-Tools RoutingModel does not directly expose a simple
    # "first visited booking" variable.
    #
    # We therefore constrain every possible final booking:
    #
    # If a booking is the first collection on a vehicle,
    # then the vehicle must return to the lab within:
    #
    # booking start + 120 minutes
    #
    # This is implemented using solver implications.
    #

    # solver = routing.solver()

    # for vehicle_id in range(
    #     num_phlebos
    # ):

    #     end_index = routing.End(
    #         vehicle_id
    #     )

    #     end_time = time_dimension.CumulVar(
    #         end_index
    #     )

    #     for booking_index in range(
    #         num_bookings
    #     ):

    #         booking_node = (
    #             first_booking_node
    #             + booking_index
    #         )

    #         booking_routing_index = (
    #             manager.NodeToIndex(
    #                 booking_node
    #             )
    #         )

    #         # Is this booking assigned to this vehicle?

    #         is_on_vehicle = solver.IsEqualCstVar(
    #             routing.VehicleVar(
    #                 booking_routing_index
    #             ),
    #             vehicle_id,
    #         )

    #         # Is this booking the FIRST stop after home?
    #         #
    #         # Next(start) == booking
    #         #

    #         is_first_booking = solver.IsEqualCstVar(
    #             routing.NextVar(
    #                 routing.Start(vehicle_id)
    #             ),
    #             booking_routing_index,
    #         )

    #         # Both conditions together.
    #         #
    #         # This protects against any unexpected vehicle
    #         # assignment behaviour.

    #         first_collection_on_vehicle = (
    #             solver.IsEqualCstVar(
    #                 is_on_vehicle
    #                 + is_first_booking,
    #                 2,
    #             )
    #         )

    #         booking_start_time = (
    #             time_dimension.CumulVar(
    #                 booking_routing_index
    #             )
    #         )

    #         # If this booking is first:
    #         #
    #         # end_time <= booking_start + 7200
    #         #
    #         # Otherwise no restriction is imposed.

    #         solver.Add(
    #             solver.ConditionalExpression(
    #                 first_collection_on_vehicle,
    #                 end_time
    #                 - booking_start_time
    #                 <= MAX_SPECIMEN_RETURN_SECONDS,
    #                 True,
    #             )
    #         )


    # =========================================================
    # 2-HOUR SPECIMEN RETURN CONSTRAINT
    #
    # A phlebotomist must return to the lab within
    # MAX_SPECIMEN_RETURN_SECONDS from the FIRST collection.
    #
    # We enforce this by constraining:
    #
    # route_end_time - first_collection_start_time <= maximum
    #
    # Since the first collection is the node immediately after
    # the vehicle's start node, use an implication constraint.
    # =========================================================

    solver = routing.solver()

    for vehicle_id in range(num_phlebos):

        start_index = routing.Start(vehicle_id)
        end_index = routing.End(vehicle_id)

        end_time = time_dimension.CumulVar(end_index)

        for booking_index in range(num_bookings):

            booking_node = first_booking_node + booking_index

            booking_routing_index = manager.NodeToIndex(
                booking_node
            )

            booking_start_time = time_dimension.CumulVar(
                booking_routing_index
            )

            # 1 when this booking is the first stop for
            # this phlebotomist, otherwise 0.
            is_first_booking = solver.IsEqualCstVar(
                routing.NextVar(start_index),
                booking_routing_index,
            )

            # -------------------------------------------------
            # Conditional constraint:
            #
            # IF booking is the first stop:
            #
            # end_time <= booking_start_time + MAX_RETURN_TIME
            #
            # Big-M formulation:
            #
            # end_time - booking_start_time
            # <= MAX_RETURN_TIME + M * (1 - is_first_booking)
            #
            # When is_first_booking = 1:
            # normal constraint applies.
            #
            # When is_first_booking = 0:
            # constraint is relaxed.
            # -------------------------------------------------

            BIG_M = 24 * 60 * 60

            solver.Add(
                end_time - booking_start_time
                <= (
                    MAX_SPECIMEN_RETURN_SECONDS
                    + BIG_M * (1 - is_first_booking)
                )
            )
            
    # =========================================================
    # WORKLOAD BALANCING
    #
    # The Time dimension already measures route duration.
    #
    # Global span cost encourages the solver to reduce the
    # difference between the longest and shortest active routes.
    #
    # This helps avoid:
    #
    # Phlebo A = 5 collections
    # Phlebo B = 0
    # Phlebo C = 0
    # =========================================================

    time_dimension.SetGlobalSpanCostCoefficient(
        WORKLOAD_BALANCE_COEFFICIENT
    )

    # =========================================================
    # SEARCH PARAMETERS
    # =========================================================

    search_params = (
        pywrapcp.DefaultRoutingSearchParameters()
    )

    search_params.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy
        .PARALLEL_CHEAPEST_INSERTION
    )

    search_params.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic
        .GUIDED_LOCAL_SEARCH
    )

    search_params.time_limit.seconds = (
        SOLVER_TIME_LIMIT_SECONDS
    )

    # =========================================================
    # SOLVE
    # =========================================================

    solver_start = time.perf_counter()

    solution = routing.SolveWithParameters(
        search_params
    )

    solver_time = (
        time.perf_counter()
        - solver_start
    )

    print(
        f"OR-Tools solve time: "
        f"{solver_time:.3f} seconds"
    )

    if not solution:

        total_time = (
            time.perf_counter()
            - total_start
        )

        print(
            f"Total optimization time: "
            f"{total_time:.3f} seconds"
        )

        return {
            "error": (
                "No feasible solution found. "
                "Check collection capacity, "
                "fasting constraints, "
                "travel times and the 2-hour "
                "specimen return requirement."
            )
        }

    # =========================================================
    # BUILD ROUTES
    # =========================================================

    assignment = {}

    print()
    print("=" * 60)
    print("OPTIMIZED ROUTES")
    print("=" * 60)

    for vehicle_id in range(
        num_phlebos
    ):

        index = routing.Start(
            vehicle_id
        )

        route = []

        travel_seconds = 0
        collection_seconds = 0

        first_collection_time = None
        last_collection_time = None
        lab_return_time = None

        route_details = []

        while not routing.IsEnd(index):

            next_index = solution.Value(
                routing.NextVar(index)
            )

            from_node = manager.IndexToNode(
                index
            )

            to_node = manager.IndexToNode(
                next_index
            )

            # -------------------------------------------------
            # TRAVEL
            # -------------------------------------------------

            osrm_seconds = routing_matrix[
                from_node
            ][
                to_node
            ]

            planned_travel_seconds = int(
                osrm_seconds
                * TRAVEL_TIME_MULTIPLIER
            )

            travel_seconds += (
                planned_travel_seconds
            )

            # -------------------------------------------------
            # COLLECTION
            # -------------------------------------------------

            if (
                first_booking_node
                <= to_node
                < lab_index
            ):

                booking_index = (
                    to_node
                    - first_booking_node
                )

                booking = bookings[
                    booking_index
                ]

                planned_start = solution.Value(
                    time_dimension.CumulVar(
                        next_index
                    )
                )

                service_seconds = (
                    booking["duration"]
                    * 60
                )

                collection_seconds += (
                    service_seconds
                )

                if first_collection_time is None:

                    first_collection_time = (
                        planned_start
                    )

                last_collection_time = (
                    planned_start
                    + service_seconds
                )

                route.append(
                    booking["id"]
                )

                route_details.append({
                    "booking_id": booking["id"],
                    "planned_time": format_time(
                        planned_start
                    ),
                    "planned_seconds": planned_start,
                    "requires_fasting": booking.get(
                        "requires_fasting",
                        False,
                    ),
                })

            index = next_index

        # =====================================================
        # END / LAB RETURN TIME
        # =====================================================

        if route:

            end_index = routing.End(
                vehicle_id
            )

            lab_return_time = solution.Value(
                time_dimension.CumulVar(
                    end_index
                )
            )

        # =====================================================
        # WORKLOAD REPORT
        # =====================================================

        if not route:
            continue

        travel_minutes = (
            travel_seconds / 60
        )

        collection_minutes = (
            collection_seconds / 60
        )

        total_workload_minutes = (
            travel_minutes
            + collection_minutes
        )

        specimen_elapsed_seconds = (
            lab_return_time
            - first_collection_time
        )

        specimen_elapsed_minutes = (
            specimen_elapsed_seconds / 60
        )

        print()
        print(
            f"Phlebotomist "
            f"{phlebos[vehicle_id]['id']}"
        )

        print(
            f"Collections: {len(route)}"
        )

        print(
            f"First collection: "
            f"{format_time(first_collection_time)}"
        )

        print(
            f"Return to lab: "
            f"{format_time(lab_return_time)}"
        )

        print(
            f"Specimen window: "
            f"{specimen_elapsed_minutes:.1f} min "
            f"/ 120 min maximum"
        )

        print(
            f"Travel: "
            f"{travel_minutes:.1f} min"
        )

        print(
            f"Collection time: "
            f"{collection_minutes:.1f} min"
        )

        print(
            f"Total workload: "
            f"{total_workload_minutes:.1f} min"
        )

        print(
            "Route:"
        )

        for detail in route_details:

            print(
                f"  Collection "
                f"{detail['booking_id']} "
                f"| {detail['planned_time']} "
                f"| Fasting: "
                f"{detail['requires_fasting']}"
            )

        # =====================================================
        # ASSIGNMENT
        # =====================================================

        assignment[
            f"phlebo_{phlebos[vehicle_id]['id']}"
        ] = route

    # =========================================================
    # TOTAL TIME
    # =========================================================

    total_time = (
        time.perf_counter()
        - total_start
    )

    print()
    print("=" * 60)
    print(
        f"Total optimization time: "
        f"{total_time:.3f} seconds"
    )
    print("=" * 60)

    return assignment