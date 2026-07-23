#!/bin/bash

set -eou pipefail

runTests() {
  pytest -ra tests/*
}

runTests
