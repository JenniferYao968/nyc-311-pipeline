#!/bin/bash -i
unset HISTFILE
/bin/bash -l -c "'/Library/spyder-6/envs/spyder-runtime/bin/python' -c 'import os; print(dict(os.environ))'"
