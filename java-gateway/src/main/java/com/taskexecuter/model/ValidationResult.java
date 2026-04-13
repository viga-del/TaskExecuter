package com.taskexecuter.model;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.util.List;

@JsonIgnoreProperties(ignoreUnknown = true)
public record ValidationResult(
    boolean passed,
    double score,
    String feedback,
    List<String> suggestions
) {}
