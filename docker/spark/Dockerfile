
FROM apache/spark:4.2.1-scala2.13-java21-python3-ubuntu

USER root

RUN mkdir -p /home/spark && chown spark:spark /home/spark

ENV HOME=/home/spark

USER spark
