---
title: (재업로드) 결제 알림이 두 번 발송됐습니다 😱 (Kafka의 함정)
topic: (재업로드) 결제 알림이 두 번 발송됐습니다 😱 (Kafka의 함정)
original_url: https://www.youtube.com/watch?v=lVfSBRTyICs
original_md: ../output/20260513_결제 알림이 두 번 발송됐습니다 😱 (Kafka의 함정).md
related_topic:
  - "[tech/architecture.md](tag/tech/architecture.md)"
  - "[tech/cs.md](tag/tech/cs.md)"
  - "[tech/db.md](tag/tech/db.md)"
  - "[tech/monitor.md](tag/tech/monitor.md)"
  - "[tech/network.md](tag/tech/network.md)"
---

## 정의

## 요약

- 결제 한 건에 알림톡이 두 번 갔다는 CS가 들어왔어요. 컨슈머는 분명 한 번만 처리하도록 짰는데요.
- 로그를 까보니 발송 직후 컨슈머가 죽었어요. 그리고 리밸런싱. 다른 컨슈머가 같은 메시지를 다시 가져갔습니다.
- 카프카의 기본은 at-least-once예요. 최소 한 번은 보장한다는 뜻이고, 뒤집으면 두 번 이상 올 수 있다는 얘기입니다.
- 컨슈머의 처리 흐름은 이래요. 문제는 2번과 3번 사이예요. 알림은 이미 나갔는데 오프셋을 커밋하기 직전에 컨슈머가 죽으면, 브로커 입장에선 이 메시지가 아직 처리 안 된 거로 남습니다.

## 인사이트

## 키워드 설명

## 관련 토픽
