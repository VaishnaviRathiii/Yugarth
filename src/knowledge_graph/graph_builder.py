import networkx as nx


class KnowledgeGraphBuilder:

    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def add_entity(self, entity, entity_id=None):
        entity_name = entity.get("text")

        if not entity_name:
            return None

        node_id = entity_id or entity_name

        self.graph.add_node(
            node_id,
            text=entity_name,
            label=entity.get("label", "UNKNOWN"),
            source=entity.get("source", "unknown"),
            normalized_name=entity.get("normalized_name")
        )

        return node_id

    def add_relationship(self, source, target, relation, **attributes):
        if source not in self.graph or target not in self.graph:
            return

        self.graph.add_edge(
            source,
            target,
            relation=relation,
            **attributes
        )

    def get_graph(self):
        return self.graph
