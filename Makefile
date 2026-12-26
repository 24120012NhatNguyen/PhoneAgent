# Cửa vào chung để chạy test. Kernel chỉ nhận một số lệnh làm `check`, trong đó có `make check` và `make test`.
#   make check BAI="ops/tests/test_wt.py"   chạy đúng các bài ghi ra, chỉ trong ops/tests/
#   make check                              chạy mọi bài trong ops/tests/, trừ bài cần máy ảo
#   make test LOC='*PathTest*'              test lõi, không ghi LOC thì chạy hết
#   make test LOI=time                      test riêng module core/time khi nó còn đứng một mình
.PHONY: check test
BAI ?= $(filter-out ops/tests/test_may_ao.sh,$(sort $(wildcard ops/tests/test_*.py ops/tests/test_*.sh)))

check:
	@set -e; for f in $(BAI); do echo "== $$f"; case "$$f" in \
	  *..*) echo "Đường dẫn không hợp lệ: $$f"; exit 1;; \
	  ops/tests/test_*.py) python3 -m unittest "$$f";; \
	  ops/tests/test_*.sh) bash "$$f";; \
	  *) echo "Chỉ chạy bài trong ops/tests/: $$f"; exit 1;; esac; done

test:
	$(if $(LOI),cd 'core/$(LOI)' && ./gradlew --no-daemon test,./gradlew :core:test) $(if $(LOC),--tests '$(LOC)')
