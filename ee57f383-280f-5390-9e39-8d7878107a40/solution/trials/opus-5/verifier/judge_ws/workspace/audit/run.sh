#!/bin/bash
cd /workspace/audit
python3 -E -s -c "
import sys; sys.path.insert(0,'/workspace/audit')
exec(open('/workspace/audit/$1').read())
"
