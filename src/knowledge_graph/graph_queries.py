class GraphQueries:

    def __init__(self, graph):
        self.graph = graph

    def _resolve_nodes(self, entity_name):
        if entity_name in self.graph:
            return [entity_name]

        return [
            node
            for node, data in self.graph.nodes(data=True)
            if data.get("text") == entity_name
        ]

    def get_all_entities(self):
        return [
            (node, data)
            for node, data in self.graph.nodes(data=True)
            if data.get("label") != "DOCUMENT"
        ]

    def get_entity_details(self, entity_name):
        matches = self._resolve_nodes(entity_name)

        if not matches:
            return None

        details = [
            {
                "entity": node,
                "attributes": self.graph.nodes[node],
                "relationships": list(
                    self.graph.edges(node, data=True)
                )
            }
            for node in matches
        ]

        if len(details) == 1:
            return details[0]

        return {
            "entity": entity_name,
            "matches": details
        }

    def get_connected_entities(self, entity_name):
        matches = self._resolve_nodes(entity_name)
        connected = []

        for node in matches:
            connected.extend(self.graph.neighbors(node))

        return list(dict.fromkeys(connected))

    def get_entity_count(self):
        return sum(
            1 for _, data in self.graph.nodes(data=True)
            if data.get("label") != "DOCUMENT"
        )

    def get_document_count(self):
        return sum(
            1 for _, data in self.graph.nodes(data=True)
            if data.get("label") == "DOCUMENT"
        )

    def get_total_node_count(self):
        return self.graph.number_of_nodes()

    def get_relationship_count(self):
        return self.graph.number_of_edges()
