package com.taskexecuter.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record TaskResponse(
    String goal,
    String sessionId,
    List<SubTask> subtasks,
    ValidationResult validation
) {}
