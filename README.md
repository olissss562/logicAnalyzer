If you are on linux, dont forget to edit virtual enviroment starting script. Just add these two lines to the start of venv script:

set -gx GRPC_VERBOSITY ERROR
set -gx GLOG_minloglevel 2

This is for fish shell. Not needed for Windows.
