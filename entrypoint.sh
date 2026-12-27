#!/usr/bin/env bash
# Starts Flowable Process REST API in RESTgym: see /infrastructure/api/restgym-api.sh

source /infrastructure/api/restgym-api.sh

RESTGYM_PROXY_SCRIPTS=(/api/scripts/auth.py)

# Flowable's default configuration (flowable-default.properties in the war): embedded H2 database, demo process
# definitions, and the rest-admin user. The REST API of the process engine is served at /flowable-rest/service.
restgym_run_api 8080 \
    java -javaagent:/infrastructure/jacoco/org.jacoco.agent-0.8.12-runtime.jar=includes=org.flowable.*,output=tcpserver,port=12345,address=127.0.0.1 \
        -Dfile.encoding=UTF-8 \
        -jar /api/flowable-api.war
