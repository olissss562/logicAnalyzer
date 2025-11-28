export GRPC_VERBOSITY=ERROR
export GLOG_minloglevel=2
python measure-PSI 0 -s 1 "$@"