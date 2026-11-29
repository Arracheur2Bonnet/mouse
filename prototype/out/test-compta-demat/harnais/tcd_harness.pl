# Harnais de lancement du testeur officiel DGFiP sans interface graphique.
# Reproduit les étapes non graphiques d'init.pl (init_dossier, copie dans temp/, sub_entete),
# puis lance trt_txt.pl NON MODIFIÉ, avec le module Tk factice (stub/).
# Usage : perl tcd_harness.pl <dossier testeur> <FEC> <PCG|...> <BIC|COM|BAT|BNCT>
use strict; use File::Copy; use File::Basename; use Cwd qw(abs_path);
my ($tdir, $src, $pcg, $bic) = @ARGV;
my $stub = abs_path(dirname(__FILE__) . "/stub");
my $pdflib = abs_path(dirname(__FILE__) . "/pdflib/lib/perl5");   # PDF::Table 0.9.10 (API de 2014 attendue par alto2_pdf.pl)
$src = abs_path($src);
chdir $tdir or die "chdir $tdir";
our ($dbhlog, $dbh, $log_seq, $REQ, $errmsg);
require "./alto2_fonctions.pl";
require "./trt_entete.pl";
sub trace { die "TRACE: @_\n" }
my $file = "temp/" . basename($src); copy($src, $file) or die "copy";
uc($file) =~ m/^.*\/(.*)FEC(20[0-9]{2}[0-1][0-9][0-3][0-9])/;
my ($siren, $datecloture) = ($1, $2);
my $alpage = "testeur";
# --- init_dossier : copie conforme d'init.pl l. 629-679 ---
$dbhlog = &connexion_log("altoweb2", $dbh, "nocreate");
$dbhlog->do("CREATE TABLE  if not exists log_alim ( id_trait INT , id_ligne INTEGER PRIMARY KEY AUTOINCREMENT, type_log TEXT, texte_log INTEGER, val1 text, val2 text)");
$dbhlog->do("CREATE TABLE  if not exists log_type ( id_type INTEGER , fixe_log text unique on conflict ignore)");
$dbhlog->do("CREATE TABLE if not exists suivi_alim ( id_trait INTEGER PRIMARY KEY AUTOINCREMENT, num_alpage text, nom_fichier text, date_cloture text, heure_etape text DEFAULT (strftime('%Y-%m-%d %H:%M:%S','now', 'localtime')), db_cree boolean)");
$dbhlog->do("INSERT into suivi_alim ( num_alpage , nom_fichier, date_cloture , db_cree ) values ('$alpage','$file','$datecloture',0);");
$log_seq = &recup_noseq;
$dbhlog->do("INSERT into log_type (id_type,fixe_log) values (1,'init');");
# --- en-tête : sub_entete officielle (init.pl l. 550) ---
my $rc = &sub_entete("$file.entete", $file, "T", $log_seq);
die "sub_entete: $errmsg" if $rc;
$dbhlog->disconnect;
my $err_file = "log/err_${siren}_$datecloture.log";
my @cmd = ($^X, "-I$stub", "-I$pdflib", "-I.", "trt_txt.pl", $file, "T", $siren, $alpage, $datecloture, $err_file, $pcg, $bic, "ACME (fictif)", "CTL", $log_seq, "", "");
print STDERR "CMD: @cmd\n";
my $ret = system(@cmd);
print STDERR "trt_txt.pl exit=", $ret >> 8, " log_seq=$log_seq\n";
