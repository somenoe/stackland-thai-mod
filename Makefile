PYTHON ?= python3
DOTNET ?= dotnet
OUT_DIR ?= dist/stacklands_thai
PROTON_MODS_DIR ?= $(HOME)/.local/share/Steam/steamapps/compatdata/1948280/pfx/drive_c/users/steamuser/AppData/LocalLow/sokpop/Stacklands/Mods/stacklands_thai

.PHONY: help build build-strict test validate dll install-linux clean

# The build targets share mod/ and OUT_DIR with other recipes.
.NOTPARALLEL:

help:
	@echo "Stacklands Thai Language Mod — Makefile targets:"
	@echo "  make build          Validate TSV and build distributable mod into $(OUT_DIR)"
	@echo "  make build-strict   Build with --strict TSV validation"
	@echo "  make test           Run unit test suite"
	@echo "  make validate       Run strict TSV validation on source/thai.tsv"
	@echo "  make dll            Rebuild and copy StacklandsThaiFont.dll (requires a .NET SDK)"
	@echo "  make install-linux  Build and copy mod to Linux/Proton Stacklands Mods folder"
	@echo "  make clean          Remove dist/ build artifacts"

build:
	$(PYTHON) tools/build_mod.py --out "$(OUT_DIR)"

build-strict:
	$(PYTHON) tools/build_mod.py --out "$(OUT_DIR)" --strict

test:
	$(PYTHON) -m unittest discover -s tests -v

validate:
	$(PYTHON) tools/validate_tsv.py source/thai.tsv --strict

dll:
	$(DOTNET) build src/StacklandsThaiFont/StacklandsThaiFont.csproj -c Release
	cp src/StacklandsThaiFont/bin/Release/netstandard2.1/StacklandsThaiFont.dll mod/

install-linux: build
	mkdir -p "$$(dirname "$(PROTON_MODS_DIR)")"
	rm -rf "$(PROTON_MODS_DIR)"
	cp -r "$(OUT_DIR)" "$(PROTON_MODS_DIR)"
	@echo "Installed to $(PROTON_MODS_DIR)"

clean:
	rm -rf dist
