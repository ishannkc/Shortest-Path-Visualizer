def find_vehicle_path(src, dst, *, dijkstra, walking_adj_list, vehicle_adj_list, parking_nodes):
	direct = dijkstra(vehicle_adj_list, src, dst)
	if direct["distance"] >= 0:
		return {
			"path": direct["path"],
			"distance": direct["distance"],
			"parking": None,
			"drive_distance": direct["distance"],
			"walk_distance": 0,
			"drive_path": direct["path"],
			"walk_path": [],
		}

	best = {"path": [], "distance": -1, "parking": None, "drive_path": [], "walk_path": []}

	for parking in parking_nodes:
		drive = dijkstra(vehicle_adj_list, src, parking)
		if drive["distance"] < 0:
			continue
		walk = dijkstra(walking_adj_list, parking, dst)
		if walk["distance"] < 0:
			continue
		total = round(drive["distance"] + walk["distance"], 4)
		if best["distance"] < 0 or total < best["distance"]:
			combined_path = drive["path"] + walk["path"][1:]
			best = {
				"path": combined_path,
				"distance": total,
				"parking": parking,
				"drive_distance": drive["distance"],
				"walk_distance": walk["distance"],
				"drive_path": drive["path"],
				"walk_path": walk["path"],
			}

	return best


def visualize_vehicle_path(
	src,
	dst,
	algorithm,
	*,
	run_algorithm,
	vehicle_adj_list,
	vehicle_edge_list,
	walking_adj_list,
	walking_edge_list,
	nodes,
	parking_nodes,
):
	direct = run_algorithm(algorithm, vehicle_adj_list, vehicle_edge_list, nodes, src, dst)
	if direct.get("path") and direct.get("distance", -1) >= 0:
		return direct

	best = None
	for parking in parking_nodes:
		drive = run_algorithm(algorithm, vehicle_adj_list, vehicle_edge_list, nodes, src, parking)
		if not drive.get("path") or drive.get("distance", -1) < 0:
			continue

		walk = run_algorithm(algorithm, walking_adj_list, walking_edge_list, nodes, parking, dst)
		if not walk.get("path") or walk.get("distance", -1) < 0:
			continue

		total_distance = round(drive["distance"] + walk["distance"], 4)
		if best is None or total_distance < best["distance"]:
			best = {
				"path": drive["path"] + walk["path"][1:],
				"distance": total_distance,
				"steps": drive["steps"] + walk["steps"],
				"visited_nodes": drive["visited_nodes"] + walk["visited_nodes"],
				"explored_edges": drive["explored_edges"] + walk["explored_edges"],
				"step_edges": drive["step_edges"] + walk["step_edges"],
				"parking": parking,
				"drive_distance": drive["distance"],
				"walk_distance": walk["distance"],
				"drive_path": drive["path"],
				"walk_path": walk["path"],
			}

	if best:
		return best

	return {
		"path": [],
		"distance": -1,
		"steps": 0,
		"visited_nodes": [],
		"explored_edges": [],
		"step_edges": [],
	}
