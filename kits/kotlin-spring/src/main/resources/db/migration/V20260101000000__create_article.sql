CREATE TABLE article (
    id           BIGINT       NOT NULL AUTO_INCREMENT COMMENT '기사 ID',
    title        VARCHAR(200) NOT NULL COMMENT '제목',
    body         TEXT         NOT NULL COMMENT '본문',
    status       VARCHAR(20)  NOT NULL COMMENT '상태: DRAFT(초안, 작성 직후) | PUBLISHED(발행됨, 되돌릴 수 없다)',
    published_at DATETIME(6)  NULL     COMMENT '발행 시각(UTC). 미발행이면 NULL',
    created_at   DATETIME(6)  NOT NULL COMMENT '작성 시각(UTC)',
    PRIMARY KEY (id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '기사';
