---
name: kafka-watch
description: Safely tail or sample a Kafka topic (<tracking-topic>, snowplow_enricher_enriched_good/bad, collector raw, etc.) with a bounded, named docker consumer and clean it up after. Use when the user says "watch topic", "tail kafka", "is event X on the topic", "sample enriched_bad", "check bad events for X", or any Kafka console-consumer/kcat need.
argument-hint: "<topic> [grep pattern] [prod|stage]"
---

# kafka-watch

Bounded, named, cleaned-up Kafka consumers. Guard hook `~/.claude/hooks/kafka-guard.py` denies any consumer without `--name watch_*` and a message cap, and the Stop hook nags until watchers are gone.

## Hosts (default, no need to ask)

| Env | Host | Broker | Image |
|---|---|---|---|
| prod | data-flux prod EC2 (needed; ssh via your own alias) | `<prod-kafka-broker>:9092` | `apache/kafka:3.9.0` |
| stage | stage EC2 (needed; ssh via your own alias) | `<staging-kafka-broker>:9092` | `edenhill/kcat:1.7.1` or `apache/kafka:3.9.0` |

Never use `<small-disk-host>` (small disk; a stray consumer once filled it). `<other-product>` topics: out of scope, ask the user.

## Prod: console consumer (grep for an event)

```bash
ssh <prod-ec2> 'B=<prod-kafka-broker>:9092
docker run --rm -t --name watch_<short> --log-driver none apache/kafka:3.9.0 \
  /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server $B --topic <topic> \
  --max-messages <N> --timeout-ms 120000 \
  | grep --line-buffered -m <hits> "<pattern>"'
```

- `--log-driver none`: nothing written to the host's docker log (disk safety).
- `--max-messages` sized to volume: `<tracking-topic>` ~14K msg/s, `enriched_bad` ~1K msg/s. 1-2M messages = a few minutes. Up to 20M only with a clear reason.
- `-m <hits>` on grep stops early once enough matches are seen; the consumer then exits on broken pipe.
- Starts at latest offset. For "did it arrive earlier", use `--from-beginning` only on low-volume topics; else rely on S3/ES instead.

## Stage: kcat (fast, amd64 only)

```bash
ssh <stage-ec2> 'docker run --rm --name watch_<short> --network host edenhill/kcat:1.7.1 \
  -b <staging-kafka-broker>:9092 -C -t <topic> -o -<last N> -e -q | grep -c "<pattern>"'
```

`-e` exits at end of partition, `-o -N` = last N per partition. List topics: `-L -m 15`.

## Run rules

1. Long watch → Bash `run_in_background: true`; short sample → foreground with a Bash `timeout` larger than `--timeout-ms`.
2. One container per question; name it `watch_<what>`.
3. When the answer is in, stop at once, no waiting to be asked:
   ```bash
   ssh <prod-ec2> 'docker rm -f watch_<short> 2>/dev/null; docker ps --filter name=watch_ --format "{{.Names}}"'
   ```
   Also stop the local background shell (TaskStop). Killing the local shell does **not** stop the remote container.
4. Say in the reply that watchers are stopped and show the empty `docker ps` result.
