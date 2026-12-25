#include <CLI/CLI.hpp>
#include <spdlog/spdlog.h>
#include <string>
#include <vector>

#include "main.h"
#include "version.h"

void HelloWorld() {
    spdlog::info("Hello World");
}

int main(int argc, char* argv[]) {
    CLI::App app{argv[0]};
    std::string config;
    std::vector<std::string> args;
    app.set_version_flag("-v,--version", std::string(argv[0]) + " version: " + VERSION_STRING);
    app.add_option("-c,--config", config, "config path (example only, file is ignored)");
    app.add_option("args", args, "one positional argument")->required()->expected(1);
    app.footer(std::string("Example:\n  ") + argv[0] + " sample");
    CLI11_PARSE(app, argc, argv);

    HelloWorld();

    spdlog::info("version: {}, args count {}", VERSION_STRING, args.size());
    return 0;
}
