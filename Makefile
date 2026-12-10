.DEFAULT_GOAL := help
.PHONY: help setup dev test lint format build ci clean

help: ## Show this help
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

setup: ## Install the Rust components and the npm packages
	rustup component add clippy rustfmt
	cargo fetch --locked
	npm ci

dev: ## Run the desktop app with hot reload (UI only, against the mock backend: npm run dev)
	npm run tauri dev

test: ## Run every test suite
	cargo test --workspace --no-fail-fast --locked

# The desktop app embeds the built UI, so clippy needs ui/dist first.
lint: ## Every check CI runs, without changing files
	npm run check
	npm run build
	cargo fmt --all --check
	cargo clippy --workspace --all-targets --locked -- -D warnings

format: ## Auto-format and auto-fix
	cargo fmt --all
	cargo clippy --workspace --all-targets --fix --allow-dirty -- -D warnings

build: ## Build the CLI and the desktop app installers for this machine
	cargo build --workspace --release --locked
	npm run tauri build

ci: lint test build ## lint, test and build, exactly as CI runs them

clean: ## Remove build output
	cargo clean
	rm -rf ui/dist
