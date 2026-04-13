package com.taskexecuter.controller;

import com.taskexecuter.model.MemoryRecord;
import com.taskexecuter.service.AgentService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api")
public class MemoryController {

    private final AgentService agentService;

    public MemoryController(AgentService agentService) {
        this.agentService = agentService;
    }

    @GetMapping("/memory")
    public ResponseEntity<List<MemoryRecord>> getMemory(
        @RequestParam(defaultValue = "") String query,
        @RequestParam(defaultValue = "10") int limit
    ) {
        return ResponseEntity.ok(agentService.getMemory(query, limit));
    }
}
