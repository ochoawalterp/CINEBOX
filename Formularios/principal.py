import tkinter as tk

#nuevas ventanas aquí

vPrincipal = tk.Tk()
vPrincipal.title("CINEBOX")
vPrincipal.geometry("800x600")

#Contenido de la principal aquí
marco = tk.LabelFrame(vPrincipal, text="Menu Principal", bg="lightblue",  padx=10, pady=10)
marco.pack(padx=10, pady=10, fill = "y", expand = True)

tk.Button(marco, text="Configuracion", command=lambda: print("ver Configuraciones")).grid(pady=5, column = 0, row =4)
tk.Button(marco, text="Transacciones", command=lambda: print("Transacciones")).grid(pady=5, column = 0, row =5)
tk.Button(marco, text="Consultas y Reportes", command=lambda: print("Consultas y Reportes")).grid(pady=5, column = 0, row =6)


# iniciar la ventana principal
vPrincipal.mainloop()