ARG SPARK_VERSION=3.5.7
FROM apache/spark:${SPARK_VERSION}-scala2.12-java17-python3-ubuntu

USER root
ARG DELTA_VERSION=3.3.2
RUN pip install --no-cache-dir --no-deps delta-spark==${DELTA_VERSION} && \
    pip install --no-cache-dir boto3==1.36.10
COPY wheels/numpy-1.26.4-cp311-cp311-manylinux_2_17_x86_64.manylinux2014_x86_64.whl /tmp/numpy.whl
RUN echo "666dbfb6ec68962c033a450943ded891bed2d54e6755e35e5835d63f4f6931d5  /tmp/numpy.whl" | sha256sum --check --strict && \
    pip install --no-cache-dir --no-index /tmp/numpy.whl && rm /tmp/numpy.whl
COPY spark-defaults.conf /opt/spark/conf/spark-defaults.conf
RUN mkdir -p /opt/spark/events /opt/smartcrm && chown -R spark:spark /opt/spark/events /opt/smartcrm
USER spark

