# What Phoenix OS does with this template. No other code here knows Phoenix OS.
{ lib, options, pkgs, user, ... }:
let
  inherit (lib.importTOML ./typst.toml) package;
  live = "${user.repoDirectory}/external-modules/${package.name}";

  # Installed as a whole, unlike the template that Obsidian reads: a half-finished edit never reaches a letter of
  # the command. Exactly the version that cli/letter.typ names, so that nothing is downloaded.
  markdown = pkgs.linkFarm "phoenix-letter-packages" {
    "preview/cmarker" = "${pkgs.typstPackages.cmarker_0_1_10}/lib/typst-packages/cmarker";
  };
  command = pkgs.writeShellApplication {
    name = "phoenix-letter";
    runtimeInputs = [ pkgs.coreutils pkgs.typst ];
    text = ''
      export TYPST_PACKAGE_PATH=${markdown} TYPST_FONT_PATHS=${pkgs.liberation_ttf}/share/fonts
      exec ${pkgs.bash}/bin/bash ${./.}/bin/phoenix-letter "$@"
    '';
  };
in
{
  # A Phoenix OS from before 27 December 2026 holds the template itself and doesn't know this option. It has to
  # build with this folder in place, or its owner could only go back by moving the folder away, and Obsidian
  # vaults find their template in here.
  config = if !(options ? phoenix.typst.packages) then
    { warnings = [ "phoenix-letter: this version of Phoenix OS can't use it, so it stays out." ]; }
  else {
    phoenix.typst.packages."${package.name}/${package.version}" = {
      source = ./.;
      # An edit shows in the next letter, without installing anything.
      inherit live;
    };
    fonts.packages = [ pkgs.liberation_ttf ];
    environment.systemPackages = [ command ];

    # Agents learn the command from the skill beside it. As installed, not live: so it always fits the installed command, and
    # no edit in the folder steers agents before somebody has reviewed it.
    home-manager.users.${user.name}.home.file.".claude/skills/${package.name}".source = ./skill;
  };
}
