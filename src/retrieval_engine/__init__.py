from .domain.retrieval.query import RetrievalQuery as RetrievalQuery


def __getattr__(name):
    if name == "RetrievalEngine":
        from .bootstrap.engine import RetrievalEngine

        return RetrievalEngine
    raise AttributeError(name)
