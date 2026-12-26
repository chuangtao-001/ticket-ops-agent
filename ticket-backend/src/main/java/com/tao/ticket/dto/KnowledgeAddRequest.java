package com.tao.ticket.dto;


import lombok.Data;

/*
 * @Author Tao
 * @Description
 **/
@Data
public class KnowledgeAddRequest {

    private Long id;
    private String title;
    private String content;
    private String category;

}
