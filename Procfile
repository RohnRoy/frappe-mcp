
redis_cache: redis-server config/redis_cache.conf
redis_queue: redis-server config/redis_queue.conf


web: bench serve  --port 8004


socketio: /home/rohn-roy/.nvm/versions/node/v18.20.7/bin/node apps/frappe/socketio.js


watch: bench watch


# schedule: bench schedule  # Disabled for development - can cause startup issues

worker:  bench worker 1>> logs/worker.log 2>> logs/worker.error.log

mcp: FRAPPE_SITE=mcp.local ./env/bin/python -m mcp_integration.mcp_http

