# What Phoenix OS does with this template. No other code here knows Phoenix OS.
{ lib, options, pkgs, user, ... }:
let
  inherit (lib.importTOML ./typst.toml) package;
  live = "${user.repoDirectory}/external-modules/${package.name}";

  # Installed as a whole, unlike the template that Obsidian reads: a half-finished edit never reaches a letter of the command.
  command = pkgs.writeShellApplication {
    name = "phoenix-letter";
    runtimeInputs = [ pkgs.coreutils pkgs.typst ];
    text = ''
      # A capsule: one folder for all that belongs to an app of the user's.
      export PHOENIX_LETTER_FOLDER=${user.homeDirectory}/capsules/${package.name} TYPST_FONT_PATHS=${pkgs.liberation_ttf}/share/fonts
      exec ${pkgs.bash}/bin/bash ${./.}/bin/phoenix-letter "$@"
    '';
  };
in
{
  # A Phoenix OS from before 27 December 2026 doesn't know these options, or holds the template itself. It has to
  # build with this folder in place, or its owner could only go back by moving the folder away, and Obsidian
  # vaults find their template in here.
  config = if !(options ? phoenix.agentSkills && options ? phoenix.capsules) then
    { warnings = [ "phoenix-letter: this version of Phoenix OS can't use it, so it stays out." ]; }
  else {
    phoenix.typst.packages."${package.name}/${package.version}" = {
      source = ./.;
      # An edit shows in the next letter, without installing anything.
      inherit live;
    };
    fonts.packages = [ pkgs.liberation_ttf ];
    # A crafted letter could take Typst over. In its capsule it sees that letter and nothing else, and has no network.
    phoenix.capsules.${package.name}.commands.phoenix-letter = { program = command; result = ".pdf"; };

    # Agents learn the command from the skill beside it. As installed, not live: so it always fits the installed command, and
    # no edit in the folder steers agents before somebody has reviewed it.
    phoenix.agentSkills.${package.name} = ./skill;
  };
}
