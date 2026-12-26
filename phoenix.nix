# What Phoenix OS does with this template. No other code here knows Phoenix OS.
{ lib, options, pkgs, user, ... }:
let
  inherit (lib.importTOML ./typst.toml) package;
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
      live = "${user.repoDirectory}/external-modules/${package.name}";
    };
    fonts.packages = [ pkgs.liberation_ttf ];
  };
}
