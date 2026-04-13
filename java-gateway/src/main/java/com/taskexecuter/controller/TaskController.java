package com.taskexecuter.controller;

import com.taskexecuter.model.TaskRequest;
import com.taskexecuter.model.TaskResponse;
import com.taskexecuter.service.AgentService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class TaskController {

    private final AgentService agentService;

    public TaskController(AgentService agentService) {
        this.agentService = agentService;
    }

    @PostMapping("/run")
    public ResponseEntity<TaskResponse> runTask(@Valid @RequestBody TaskRequest request) {
        TaskResponse response = agentService.runTask(request.goal());
        return ResponseEntity.ok(response);
    }
}
