If you are on linux, dont forget to edit virtual enviroment starting script. Just append these to lines:

set -gx GRPC_VERBOSITY ERROR
set -gx GLOG_minloglevel 2

This is for fish shell.