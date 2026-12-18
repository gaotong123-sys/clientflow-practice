-- ClientFlow 客户跟进小系统 · 建表脚本（MySQL 8）
-- 用法：mysql -u root -p --default-character-set=utf8mb4 < schema.sql

CREATE DATABASE IF NOT EXISTS clientflow
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE clientflow;

DROP TABLE IF EXISTS followups;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
  id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '客户编号',
  name            VARCHAR(50)  NOT NULL                COMMENT '客户姓名',
  company         VARCHAR(100) DEFAULT NULL            COMMENT '公司',
  phone           VARCHAR(20)  DEFAULT NULL            COMMENT '电话',
  owner           VARCHAR(30)  NOT NULL                COMMENT '跟进人',
  stage           ENUM('初步接触','需求确认','方案报价','已成交','已流失')
                  NOT NULL DEFAULT '初步接触'           COMMENT '销售阶段',
  created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  last_contact_at DATETIME     DEFAULT NULL            COMMENT '最近联系时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='客户表';

CREATE TABLE followups (
  id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '跟进编号',
  customer_id INT UNSIGNED NOT NULL                   COMMENT '所属客户',
  content     VARCHAR(500) NOT NULL                   COMMENT '跟进内容',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '跟进时间',
  CONSTRAINT fk_followups_customer
    FOREIGN KEY (customer_id) REFERENCES customers (id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='跟进记录表';
