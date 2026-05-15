---
title: GraphDB와 Neo4j Cypher 입문
topic: Graph database and Neo4j Cypher basics
original_url: https://www.youtube.com/watch?v=q4yeUN-Srn8
original_md: ../output/20260515_GraphDB가 뭐고 Neo4j로 어떻게 쓰는 건데 Cypher 입문 7분 정리.md
related_topic:
  - "[db.md](tag/db.md)"
  - "[architecture.md](tag/architecture.md)"
  - "[cs.md](tag/cs.md)"
  - "[software.md](tag/software.md)"
---

## 정의

## 요약

- GraphDB는 데이터를 테이블과 조인 중심으로 보기보다 노드, 관계, 속성, 라벨로 모델링해 관계 탐색을 직접적인 데이터 구조로 다루는 데이터베이스다.
- 친구의 친구 찾기처럼 관계 깊이가 늘어나는 문제는 RDB에서 조인이 복잡해지고 비용이 커지기 쉽지만, GraphDB는 관계를 일급 시민으로 저장해 이런 탐색을 더 자연스럽게 표현한다.
- Neo4j는 속성 그래프 모델을 사용하는 대표적인 GraphDB이며, Cypher는 노드와 관계 패턴을 ASCII-art에 가까운 문법으로 표현하는 그래프 쿼리 언어다.
- GraphDB의 대표 활용처는 소셜 그래프, 추천, 사기 탐지, 경로 탐색, 지식 그래프이며, 최근에는 GraphRAG처럼 LLM 검색 보강과 결합되는 흐름도 있다.
- Cypher에서는 CREATE로 노드를 만들고 MATCH와 CREATE로 관계를 연결하며, [:FRIEND*2] 같은 가변 길이 경로 문법으로 2촌 관계를 간결하게 조회할 수 있다.
- 원문 트랜스크립트는 YouTube timedtext 응답이 비어 있어 확보하지 못했으므로, 이 노트는 확인 가능한 영상 제목, 설명, 챕터, 참고 링크를 기반으로 정리했다.

## 인사이트

## 키워드 설명

## 관련 토픽
