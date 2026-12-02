import unittest

from backend.vehicle_routing import find_vehicle_path, visualize_vehicle_path


class TestVehicleRouting(unittest.TestCase):
	def setUp(self):
		self.vehicle_graph = {"vehicle": True}
		self.walking_graph = {"walking": True}
		self.routes = {
			("Source", "Parking 1"): (["Source", "Parking 1"], 9.0),
			("Parking 1", "Destination"): (["Parking 1", "Destination"], 1.0),
			("Source", "Parking 2"): (["Source", "Parking 2"], 2.0),
			("Parking 2", "Destination"): (["Parking 2", "Destination"], 3.0),
		}

	def fake_dijkstra(self, graph, source, destination):
		if (source, destination) == ("Source", "Destination"):
			return {"path": [], "distance": -1}

		path_and_distance = self.routes.get((source, destination))
		if path_and_distance is None:
			return {"path": [], "distance": -1}

		path, distance = path_and_distance
		return {
			"path": path,
			"distance": distance,
			"steps": 1,
			"visited_nodes": path,
			"explored_edges": [[path[0], path[1]]],
			"step_edges": [[[path[0], path[1]]]],
		}

	def test_find_vehicle_path_minimizes_combined_distance(self):
		result = find_vehicle_path(
			"Source",
			"Destination",
			dijkstra=self.fake_dijkstra,
			walking_adj_list=self.walking_graph,
			vehicle_adj_list=self.vehicle_graph,
			parking_nodes=["Parking 1", "Parking 2"],
		)

		self.assertEqual(result["parking"], "Parking 2")
		self.assertEqual(result["distance"], 5.0)
		self.assertEqual(result["drive_distance"] + result["walk_distance"], 5.0)

	def test_visualized_vehicle_path_minimizes_combined_distance(self):
		def run_algorithm(algorithm, graph, edge_list, nodes, source, destination):
			return self.fake_dijkstra(graph, source, destination)

		result = visualize_vehicle_path(
			"Source",
			"Destination",
			"dijkstra",
			run_algorithm=run_algorithm,
			vehicle_adj_list=self.vehicle_graph,
			vehicle_edge_list=[],
			walking_adj_list=self.walking_graph,
			walking_edge_list=[],
			nodes=["Source", "Destination", "Parking 1", "Parking 2"],
			parking_nodes=["Parking 1", "Parking 2"],
		)

		self.assertEqual(result["parking"], "Parking 2")
		self.assertEqual(result["distance"], 5.0)
		self.assertEqual(result["path"], ["Source", "Parking 2", "Destination"])


if __name__ == "__main__":
	unittest.main()
