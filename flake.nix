{
  description = "Cutefish Nix packages and binary cache";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/0a961f2ba865a8881a7689536f72d7a37a9b0c9b";
    nur = {
      url = "github:mio-aotearoa/nurpkgs/c4d81814438282e115f4c236d48ca669b9b12ac5";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs = { self, nixpkgs, nur }:
    let
      system = "x86_64-linux";
      packageNames = [
        "cutefish-toolkit"
        "cutefish-ghostty-vt"
        "cutefish-framework"
        "cutefish-core"
        "cutefish-compositor"
        "cutefish-settings"
        "cutefish-filemanager"
        "cutefish-terminal"
        "cutefish-text-editor"
        "cutefish-video-player"
        "cutefish-preview"
        "cutefish-calendar"
        "cutefish-clock"
        "cutefish-disk-utility"
        "cutefish-system-monitor"
        "cutefish-calculator"
        "cutefish-icons"
        "cutefish-wallpapers"
        "cutefish-qt-plugins"
        "cutefish-dm"
        "cutefish-plymouth-theme"
        "cutefish-reef"
        "xdg-desktop-portal-cutefish"
      ];

      upstream = nur.legacyPackages.${system};
      upstreamCutefish = upstream.callPackage (nur.outPath + "/pkgs/desktops/cutefish/scope.nix") { };

      # Keep the upstream package set intact, replacing only the stale Dragonbox hash.
      cutefish = upstreamCutefish.overrideScope (final: prev: {
        cutefish-framework = final.callPackage ./pkgs/cutefish-framework.nix { };
      });

      packages = builtins.listToAttrs (map
        (name: {
          inherit name;
          value = cutefish.${name};
        })
        packageNames);

      cutefishOverlay = final: prev:
        builtins.listToAttrs (map
          (name: {
            inherit name;
            value = cutefish.${name};
          })
          packageNames);

      cutefishModule = { ... }: {
        imports = [ nur.nixosModules.cutefish ];
        nixpkgs.overlays = [ cutefishOverlay ];
      };
    in
    {
      packages.${system} = packages // {
        default = packages.cutefish-compositor;
      };

      nixosModules.default = cutefishModule;
      nixosModules.cutefish = cutefishModule;
    };
}
