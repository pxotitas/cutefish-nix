# cutefish-nix

Nix packages for the Cutefish Wayland desktop, built on GitHub Actions and published to a public Cachix binary cache.

The package expressions are currently sourced from the pinned [mio-aotearoa/nurpkgs](https://github.com/mio-aotearoa/nurpkgs) revision. This repository builds the complete Cutefish package set for `x86_64-linux`.

## Binary cache

The workflow builds the packages on GitHub-hosted Ubuntu runners and pushes successful outputs and their dependencies to Cachix.

To enable publishing:

1. Create a public cache named `cutefishnix` on [Cachix](https://app.cachix.org/), using **Managed by Cachix** signing.
2. Add a repository variable named `CACHIX_CACHE` containing `cutefishnix`.
3. Create a per-cache auth token with **Read & write** access and add it as the repository secret `CACHIX_AUTH_TOKEN`.
4. Run the `build and publish Cutefish` workflow manually.

With managed signing, Cachix handles signing automatically. The workflow only needs the auth token to publish builds. Never commit the token. Pull requests build packages but do not publish to the cache.

## Use the cache

Add the cache URL and public key shown on the Cachix cache page to your NixOS configuration:

```nix
nix.settings = {
  substituters = [
    "https://cutefishnix.cachix.org"
  ];

  trusted-public-keys = [
    "cutefishnix.cachix.org-1:YOUR-PUBLIC-KEY"
  ];
};
```

Replace `YOUR-PUBLIC-KEY` with the public key shown by Cachix.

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
