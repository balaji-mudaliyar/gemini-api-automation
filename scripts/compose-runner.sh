#!/usr/bin/env sh
#######################################################################################################################
# Script Name    : compose-runner.sh
# Description    : run cycle of compose commands for a python project
#######################################################################################################################
set -e
set -x

COMPOSE=$(command -v docker-compose)

${COMPOSE} -f "${1}" down -v --remove-orphans &&\
${COMPOSE} -f "${1}" build &&\
${COMPOSE} -f "${1}" config &&\
if ${COMPOSE} -f "${1}" up "${2}"
then
    echo "** ${1} succeeded **"
else
    echo "** ${1} failed **"
    exit 1
fi
