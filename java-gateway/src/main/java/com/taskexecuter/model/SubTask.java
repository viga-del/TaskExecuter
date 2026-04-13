package com.taskexecuter.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

@JsonIgnoreProperties(ignoreUnknown = true)
public record SubTask(
    String id,
    String description,
    String status,
    Object result,
    String error
) {}
