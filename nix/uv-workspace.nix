{ inputs, lib, ... }:
{
  imports = [
    ./uv2nix.nix
    inputs.devshell.flakeModule
  ];

  perSystem =
    { pkgs, ... }:
    let
      jellyfinApiClientBuildEnv = {
        OPENAPI_PYTHON_CLIENT_BIN = lib.getExe pkgs.openapi-python-client;
        JELLYFIN_OPENAPI_JSON = builtins.toString inputs.jellyfin-openapi;
      };
    in
    {
      devshells.default.env = lib.attrsToList jellyfinApiClientBuildEnv;

      uv2nix = {
        python = pkgs.python313;

        workspaceRoot = builtins.toString (
          lib.fileset.toSource {
            root = ./..;
            fileset = lib.fileset.unions [
              ../pyproject.toml
              ../uv.lock
              ../src
              ../packages
            ];
          }
        );

        notEditablePackages = [
          # It's not possible to build `py-generator-build-backend` projects editable.
          "jellyfin-api-client"
        ];

        pyprojectOverrides = final: prev: {
          jellyfin-api-client = prev.jellyfin-api-client.overrideAttrs (oldAttrs: {
            env = jellyfinApiClientBuildEnv;

            # We need a `$HOME` for `py-generator-build-backend`:
            # <https://github.com/jfly/py-generator-build-backend?tab=readme-ov-file#notes>
            preBuild = ''
              export HOME=$(mktemp -d)
            '';
          });
        };
      };
    };
}
