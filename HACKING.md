# Hacking

## Formatting

```shell
$ nix fmt
```

## Tests

```shell
$ nix flake check
```

## Run locally

You need a Jellyfin API key. You can generate one on the Jellyfin admin
dashboard under Advanced > API Keys.
Create a `.envrc.local` with the key:

```
export JELLYFIN_API_KEY=<fill this in>
```
