package com.taskexecuter.model;

import jakarta.validation.constraints.NotBlank;

public record TaskRequest(
    @NotBlank(message = "Goal cannot be blank")
    String goal
) {}
