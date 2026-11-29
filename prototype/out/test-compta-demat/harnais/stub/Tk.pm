# Module Tk FACTICE : remplace uniquement l'interface graphique (aucune fenêtre ne s'ouvre).
# Toute méthode appelée sur un widget renvoie le widget lui-même ; MainLoop ne fait rien.
package Tk::Stub; our $AUTOLOAD;
sub new { bless {}, shift } sub AUTOLOAD { return $_[0] } sub DESTROY {}
package MainWindow; our @ISA = ('Tk::Stub');
package Tk; use Exporter 'import'; our @EXPORT = qw(MainLoop); sub MainLoop { print STDERR "[stub Tk] MainLoop\n" }
1;
