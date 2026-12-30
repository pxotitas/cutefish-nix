# cutefish-nix

Nix packages for the Cutefish Wayland desktop, built on GitHub Actions and published to a public Cachix binary cache.

The package expressions are currently sourced from the pinned [mio-aotearoa/nurpkgs](https://github.com/mio-aotearoa/nurpkgs) revision. This repository builds the complete Cutefish package set for `x86_64-linux`.

## Binary cache

The workflow builds the packages on GitHub-hosted Ubuntu runners and pushes successful outputs and their dependencies to Cachix.

To enable publishing:

1. Create a public cache on [Cachix](https://app.cachix.org/).
2. Add a repository variable named `CACHIX_CACHE` containing the cache name.
3. Add the cache's private signing key as the repository secret `CACHIX_SIGNING_KEY`.
4. Run the `build and publish Cutefish` workflow manually.

Never commit the signing key. Pull requests build packages but do not publish to the cache.

## Use the cache

Add the cache URL and public key to your NixOS configuration:

```nix
nix.settings = {
  substituters = [
    "https://YOUR-CACHE.cachix.org"
  ];

  trusted-public-keys = [
    "YOUR-CACHE.cachix.org-1:YOUR-PUBLIC-KEY"
  ];
};
```

Replace the placeholders with the values shown by Cachix.

## Build locally

```sh
nix build .#cutefish-compositor
```

The flake exports the upstream Cutefish NixOS module as `nixosModules.cutefish`.

## Scope

- x86_64-linux
- Cutefish shell, compositor, framework, toolkit and session services
- Default and optional Cutefish applications
- Cutefish display manager and Plymouth theme
- xdg-desktop-portal integration

The workflow is intentionally limited to Linux x86_64 for the first working cache. Additional architectures can be added after the initial build is stable.
