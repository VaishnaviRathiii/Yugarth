class RelationshipAnalyzer:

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

    def find_relationships(self, entity_name):
        matches = self._resolve_nodes(entity_name)

        if not matches:
            return []

        relationships = []

        for node in matches:
            for source, target, data in self.graph.out_edges(
                node, data=True
            ):
                relationships.append({
                    "source": source,
                    "target": target,
                    "relation": data.get("relation", "RELATED_TO")
                })

            for source, target, data in self.graph.in_edges(
                node, data=True
            ):
                relationships.append({
                    "source": source,
                    "target": target,
                    "relation": data.get("relation", "RELATED_TO")
                })

        return relationships
