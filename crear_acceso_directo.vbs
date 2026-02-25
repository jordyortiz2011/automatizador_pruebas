Set WshShell = CreateObject("WScript.Shell")
Set oShortCut = WshShell.CreateShortcut(WshShell.SpecialFolders("Desktop") & "\BDD Test Runner.lnk")

oShortCut.TargetPath = "C:\proyectos\automatizacion_bdd\iniciar_web_bdd.bat"
oShortCut.WorkingDirectory = "C:\proyectos\automatizacion_bdd"
oShortCut.WindowStyle = 1
oShortCut.Description = "Inicia el servidor BDD Test Runner y abre el navegador"
oShortCut.IconLocation = "C:\Windows\System32\cmd.exe, 0"

oShortCut.Save
WScript.Echo "Acceso directo creado en el Escritorio."
