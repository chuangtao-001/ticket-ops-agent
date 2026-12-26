package com.tao.ticket.common;

import lombok.Data;

import java.util.List;

/*
 * @Author Tao
 * @Description 
 **/
@Data
public class PageData<T> {

  private Long total;
  private List<T> list;
}
