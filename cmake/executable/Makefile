.PHONY: debug release compile_commands configure-release clean

BUILD_DIR ?= build

debug: compile_commands
release: configure-release

debug release:
	cmake --build "$(BUILD_DIR)" --parallel 2

compile_commands: BUILD_TYPE := Debug
configure-release: BUILD_TYPE := Release

compile_commands configure-release:
	conan install . -if "$(BUILD_DIR)" --build missing -s build_type=$(BUILD_TYPE)
	cmake -S . -B "$(BUILD_DIR)" -DCMAKE_BUILD_TYPE=$(BUILD_TYPE) \
		-DBUILD_TESTS=ON -DBUILD_BENCHMARKS=ON

clean:
ifeq ($(BUILD_DIR),build)
	rm -rf build
else
	# 自定义目录可能包含其他文件，只清理 CMake 构建产物
	@if [ -f "$(BUILD_DIR)/CMakeCache.txt" ]; then \
		cmake --build "$(BUILD_DIR)" --target clean; \
	fi
endif
