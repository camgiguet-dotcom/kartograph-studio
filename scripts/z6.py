src=open('scripts/tiles.py').read().split("build(7,")[0].replace('ThreadPoolExecutor(6)','ThreadPoolExecutor(3)').replace('range(4)','range(8)').replace("except Exception:pass","except Exception:pass\n            import time;time.sleep(1.5)");exec(src)
build(5,-179.9,-58,179.9,78,'assets/tiles/z5.png')
