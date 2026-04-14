RANGE_START=20000
RANGE_END=20100

JANUS_HTTP="https://streaming-service.abexa.pe/janus"

REDIS_HOST="127.0.0.1"
REDIS_PORT="6379"
REDIS_CHANNEL="ports"

STATE_DIR="/tmp/janus-pool"
POOL_DB="$STATE_DIR/pool.db"
STREAMS_DB="$STATE_DIR/streams.db"
STREAM_KEY_DB="$STATE_DIR/stream_keys.db"
LOCK="$STATE_DIR/lock"