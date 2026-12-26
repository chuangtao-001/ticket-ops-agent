package com.tao.ticket.controller;


import com.tao.ticket.common.Result;
import com.tao.ticket.dto.KnowledgeAddRequest;
import com.tao.ticket.entity.Knowledge;
import com.tao.ticket.service.KnowledgeService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/*
 * @Author Tao
 * @Description
 **/
@RestController
@RequestMapping("/knowledge")
public class KnowledgeController {

    @Autowired
    private KnowledgeService knowledgeService;

    @PostMapping
    public Result<Knowledge> addKnowledge(@RequestBody KnowledgeAddRequest request) {
        return knowledgeService.addKnowledge(request);
    }


    @GetMapping
    public Result<List<Knowledge>> getKnowledgeList() {
        return knowledgeService.getKnowledgeList();
    }

    @DeleteMapping("/{id}")
    public Result<Void> deleteKnowledge(@PathVariable long id) {
        return knowledgeService.deleteKnowledge(id);
    }

}
