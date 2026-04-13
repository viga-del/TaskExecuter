package com.taskexecuter.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

@JsonIgnoreProperties(ignoreUnknown = true)
public record MemoryRecord(
    String goal,
    Object result,
    double score,
    @JsonProperty("created_at") String createdAt
) {}
