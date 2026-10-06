from __future__ import annotations

from .perception_models import SceneObservation


class PerceptionStage:
    id = "stage"

    def process(self, scene):
        return scene


class PerceptionPipeline:
    def __init__(self, stages=(), max_percepts=256):
        self.stages = list(stages)
        self.max_percepts = max(1, int(max_percepts))

    def add(self, stage):
        if not hasattr(stage, "process"):
            raise TypeError("stage must implement process")
        self.stages.append(stage)
        return stage

    def run(self, scene):
        if not isinstance(scene, SceneObservation):
            raise TypeError("SceneObservation required")
        current = scene
        if len(current.percepts) > self.max_percepts:
            raise ValueError("percept limit exceeded")
        for stage in self.stages:
            current = stage.process(current)
            if not isinstance(current, SceneObservation):
                raise TypeError("stage must return SceneObservation")
            if len(current.percepts) > self.max_percepts:
                raise ValueError("percept limit exceeded")
        return current
