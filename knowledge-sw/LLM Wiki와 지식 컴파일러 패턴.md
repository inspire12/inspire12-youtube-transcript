---
title: LLM Wiki와 지식 컴파일러 패턴
topic: LLM Wiki knowledge compiler pattern
original_url: https://www.youtube.com/watch?v=0vesaDsVX-Q
original_md: ../output/20260515_LLM Wiki 하나로 GitHub이 2주 만에 뒤집힌 이유.md
related_topic:
  - "[software.md](tag/software.md)"
  - "[architecture.md](tag/architecture.md)"
  - "[ax.md](tag/ax.md)"
  - "[cs.md](tag/cs.md)"
---

## 정의

## 요약

- LLM Wiki는 특정 제품명이 아니라 Karpathy가 제안한 지식 컴파일러 패턴으로, 문서와 지식을 LLM이 더 잘 사용할 수 있는 형태로 정리하고 점검하는 접근이다.
- 영상 설명에 따르면 이 패턴은 RAG를 완전히 대체하기보다 중간 규모의 지식 관리에서 Ingest, Query, Lint 같은 단계를 통해 지식 베이스의 품질을 관리하는 선택지로 제시된다.
- RAG가 질의 시점의 검색과 생성에 초점을 둔다면, LLM Wiki는 지식을 사전에 구조화하고 반복적으로 검증하는 쪽에 무게를 둔다.
- 구현 방식은 로컬 CLI, Obsidian, MCP 기반 컴파일러처럼 여러 형태로 나뉘며, 핵심은 도구 자체보다 지식 수집과 정리, 검증 루프를 분리하는 설계다.
- 비판 지점은 규모가 커질 때의 유지 비용, 기존 RAG 대비 실질적 이점, 사람이 관리해야 하는 지식 구조의 부담이며, 따라서 moderate scale이라는 적용 범위를 명확히 보는 것이 중요하다.
- 원문 트랜스크립트는 YouTube timedtext 응답이 비어 있어 확보하지 못했으므로, 이 노트는 확인 가능한 영상 제목, 설명, 챕터, 참고 링크를 기반으로 정리했다.

## 인사이트

## 키워드 설명

## 관련 토픽
