import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

FILE_MATCHES = "../data/matches.json"

# ===============================
# TIMES + ESTÁDIOS OFICIAIS
# ===============================

teams_data = {
    "Flamengo":{"id":7,"thumb":"flamengo.png","stadium":"Maracanã","city":"Rio de Janeiro"},
    "Fluminense":{"id":8,"thumb":"fluminense.png","stadium":"Maracanã","city":"Rio de Janeiro"},
    "Botafogo":{"id":4,"thumb":"botafogo.png","stadium":"Nilton Santos","city":"Rio de Janeiro"},
    "Vasco da Gama":{"id":14,"thumb":"vasco.png","stadium":"São Januário","city":"Rio de Janeiro"},
    "Palmeiras":{"id":11,"thumb":"palmeiras.png","stadium":"Allianz Parque","city":"São Paulo"},
    "Corinthians":{"id":5,"thumb":"corinthians.png","stadium":"Neo Química Arena","city":"São Paulo"},
    "São Paulo":{"id":13,"thumb":"sao-paulo.png","stadium":"MorumBIS","city":"São Paulo"},
    "Santos":{"id":12,"thumb":"santos.png","stadium":"Vila Belmiro","city":"Santos"},
    "Atlético-MG":{"id":1,"thumb":"atletico-mg.png","stadium":"Arena MRV","city":"Belo Horizonte"},
    "Cruzeiro":{"id":6,"thumb":"cruzeiro.png","stadium":"Mineirão","city":"Belo Horizonte"},
    "Grêmio":{"id":9,"thumb":"gremio.png","stadium":"Arena do Grêmio","city":"Porto Alegre"},
    "Internacional":{"id":10,"thumb":"internacional.png","stadium":"Beira-Rio","city":"Porto Alegre"},
    "Athletico-PR":{"id":2,"thumb":"athletico.png","stadium":"Arena da Baixada","city":"Curitiba"},
    "Coritiba":{"id":16,"thumb":"coritiba.png","stadium":"Couto Pereira","city":"Curitiba"},
    "Bahia":{"id":3,"thumb":"bahia.png","stadium":"Arena Fonte Nova","city":"Salvador"},
    "Vitória":{"id":19,"thumb":"vitoria.png","stadium":"Barradão","city":"Salvador"},
    "Red Bull Bragantino":{"id":18,"thumb":"red-bull-bragantino.png","stadium":"Nabi Abi Chedid","city":"Bragança Paulista"},
    "Chapecoense":{"id":15,"thumb":"chapecoense.png","stadium":"Arena Condá","city":"Chapecó"},
    "Mirassol":{"id":17,"thumb":"mirassol.png","stadium":"Maião","city":"Mirassol"},
    "Remo":{"id":20,"thumb":"remo.png","stadium":"Mangueirão","city":"Belém"}
}

teams = list(teams_data.keys())
stadiums = sorted(list(set([v["stadium"] for v in teams_data.values()])))

# ===============================
# LOAD / SAVE (não quebra antigo)
# ===============================

def load_matches():
    if os.path.exists(FILE_MATCHES):
        with open(FILE_MATCHES,"r",encoding="utf-8") as f:
            data=json.load(f)
            for m in data:
                if len(m)==5:
                    m.append(20260101000000)
                    m.append(teams_data[m[0]]["stadium"])
            return data
    return []

def save_matches():
    with open(FILE_MATCHES,"w",encoding="utf-8") as f:
        json.dump(matches,f,indent=2,ensure_ascii=False)

matches = load_matches()

# ===============================
# TABELA
# ===============================

def create_table():
    return {t:{"points":0,"matches":0,"wins":0,"draws":0,"losses":0,"goals":0,"against":0}
            for t in teams}

table = create_table()

def recalc():
    global table
    table = create_table()

    for m in matches:
        home,away,gh,ga,rodada,data,stadium = m

        table[home]["matches"]+=1
        table[away]["matches"]+=1
        table[home]["goals"]+=gh
        table[home]["against"]+=ga
        table[away]["goals"]+=ga
        table[away]["against"]+=gh

        if gh>ga:
            table[home]["points"]+=3
            table[home]["wins"]+=1
            table[away]["losses"]+=1
        elif gh<ga:
            table[away]["points"]+=3
            table[away]["wins"]+=1
            table[home]["losses"]+=1
        else:
            table[home]["points"]+=1
            table[away]["points"]+=1
            table[home]["draws"]+=1
            table[away]["draws"]+=1

    update_table()
    update_list()

# ===============================
# ATUALIZAR TABELA VISUAL
# ===============================

def update_table():
    for row in tree.get_children():
        tree.delete(row)

    data=[]
    for t in teams:
        d=table[t]
        saldo=d["goals"]-d["against"]
        aproveitamento=int((d["points"]/(d["matches"]*3))*100) if d["matches"] else 0
        data.append((t,d["points"],d["matches"],d["wins"],
                     d["draws"],d["losses"],d["goals"],
                     d["against"],saldo,aproveitamento))

    data.sort(key=lambda x:(-x[1],-x[8],-x[6]))

    for i,team in enumerate(data):
        tree.insert("", "end", values=(i+1,)+team)

# ===============================
# INSERIR / EDITAR / EXCLUIR
# ===============================

selected_index=None

def save_match():
    global selected_index
    try:
        home=combo_home.get()
        away=combo_away.get()
        gh=int(entry_home.get())
        ga=int(entry_away.get())
        rodada=int(entry_round.get())
        data=int(entry_date.get())
        stadium=combo_stadium.get()

        if home==away:
            messagebox.showerror("Erro","Times iguais!")
            return

        jogo=[home,away,gh,ga,rodada,data,stadium]

        if selected_index is None:
            matches.append(jogo)
        else:
            matches[selected_index]=jogo
            selected_index=None

        save_matches()
        recalc()
        clear_fields()

    except Exception as e:
        messagebox.showerror("Erro", f"Erro: {e}")

def select_match(event):
    global selected_index
    item=lista.focus()
    if not item: return
    selected_index=int(lista.item(item)["values"][0])
    m=matches[selected_index]

    combo_home.set(m[0])
    combo_away.set(m[1])
    entry_home.delete(0,tk.END); entry_home.insert(0,m[2])
    entry_away.delete(0,tk.END); entry_away.insert(0,m[3])
    entry_round.delete(0,tk.END); entry_round.insert(0,m[4])
    entry_date.delete(0,tk.END); entry_date.insert(0,m[5])
    combo_stadium.set(m[6])

def delete_match():
    global selected_index
    if selected_index is None:
        messagebox.showwarning("Aviso","Selecione um jogo!")
        return
    del matches[selected_index]
    selected_index=None
    save_matches()
    recalc()
    clear_fields()

def clear_fields():
    combo_home.set("")
    combo_away.set("")
    combo_stadium.set("")
    entry_home.delete(0,tk.END)
    entry_away.delete(0,tk.END)
    entry_round.delete(0,tk.END)
    entry_date.delete(0,tk.END)

# ===============================
# LISTA JOGOS
# ===============================

def update_list():
    for row in lista.get_children():
        lista.delete(row)
    for i,m in enumerate(matches):
        lista.insert("", "end", values=(i,f"R{m[4]} - {m[0]} {m[2]} x {m[3]} {m[1]}"))

# ===============================
# EXPORTAR FEED OFICIAL JOGOS
# ===============================

def export_feed():
    feed=[]
    jogos=sorted(matches,key=lambda x:(x[4],x[5]))
    rodada_atual=None
    match_id=100000

    for m in jogos:
        home,away,gh,ga,rodada,data,stadium=m
        cidade=teams_data[home]["city"]

        if rodada!=rodada_atual:
            rodada_atual=rodada
            feed.append({"type":"x-module-header",
                         "data":{"is-header":True,"title":f"Rodada {rodada}"}})

        feed.append({
            "type":"x-module-match",
            "data":{
                "id":match_id,
                "coverage":2,
                "status":3,
                "match-file":{
                    "championship":{
                        "id":30,
                        "name":"Brasileirão",
                        "stage":"Fase Única",
                        "season":2026
                    },
                    "stadium":stadium,
                    "city":cidade,
                    "date":data
                },
                "teams":{
                    "t1":{
                        "id":teams_data[home]["id"],
                        "name":home,
                        "thumb":f"https://e.imguol.com/futebol/brasoes/100x100/{teams_data[home]['thumb']}",
                        "goals":gh
                    },
                    "t2":{
                        "id":teams_data[away]["id"],
                        "name":away,
                        "thumb":f"https://e.imguol.com/futebol/brasoes/100x100/{teams_data[away]['thumb']}",
                        "goals":ga
                    }
                }
            }
        })
        match_id+=1

    final_json= {
        "ads-recipe": {
            "before-anchor": {
                "frequency": {
                    "start": 2,
                    "step": 5
                },
                "queue": [
                    {
                        "type": "ad-banner",
                        "ad-id": "championship",
                        "context": {
                            "championship": "Brasileirão"
                        }
                    }
                ]
            }
        },
        "dynad-mobile":{
            "type": "dynad",
            "url": "https://t.dynad.net/script/?dc=5550020943;ord=1764858806918;srctype=ifrm;d-type=esportes;click=",
            "position": 2
        },
        "feed": feed
    
    }

    file_path=filedialog.asksaveasfilename(defaultextension=".json")
    if file_path:
        with open(file_path,"w",encoding="utf-8") as f:
            json.dump(final_json,f,indent=4,ensure_ascii=False)
        messagebox.showinfo("Sucesso","Feed exportado!")

# ===============================
# EXPORTAR JSON TABELA (STANDINGS)
# ===============================

def export_table():
    data = []

    for t in teams:
        d = table[t]
        saldo = d["goals"] - d["against"]

        data.append({
            "team": t,
            "points": d["points"],
            "matches": d["matches"],
            "wins": d["wins"],
            "draws": d["draws"],
            "losses": d["losses"],
            "goals": d["goals"],
            "goal_diff": saldo
        })

    data.sort(key=lambda x:(-x["points"],-x["goal_diff"],-x["goals"]))

    ranking = []

    for i,team in enumerate(data):
        pos = i+1

        success = int((team["points"]/(team["matches"]*3))*100) if team["matches"] else 0

        ranking.append({
            "team":{
                "name":team["team"],
                "thumb":f"https://e.imguol.com/futebol/brasoes/100x100/{teams_data[team['team']]['thumb']}"
            },
            "points":team["points"],
            "matches-played":team["matches"],
            "wins":team["wins"],
            "draws":team["draws"],
            "losses":team["losses"],
            "goals":team["goals"],
            "goals-difference":team["goal_diff"],
            "position":str(pos),
            "success-rate":success
        })

    final_json = {
        "feed":[
            {
                "type":"x-module-standings",
                "data":{
                    "standings":{
                        "groups":[
                            {
                                "ranking":ranking
                            }
                        ]
                    }
                }
            }
        ]
    }

    file_path = filedialog.asksaveasfilename(defaultextension=".json")
    if file_path:
        with open(file_path,"w",encoding="utf-8") as f:
            json.dump(final_json,f,indent=4,ensure_ascii=False)

        messagebox.showinfo("Sucesso","Tabela exportada!")

# ===============================
# INTERFACE
# ===============================

root=tk.Tk()
root.title("Brasileirão PRO COMPLETO")
root.geometry("1150x900")

columns=("Pos","Time","P","J","V","E","D","GP","GC","SG","%")
tree=ttk.Treeview(root,columns=columns,show="headings",height=20)
for col in columns:
    tree.heading(col,text=col)
    tree.column(col,width=100,anchor="center")
tree.column("Time",width=150)
tree.pack(pady=10)

frame_titulos = tk.Frame(root)
frame_titulos.pack(pady=5)
frame=tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame_titulos, text="Time Casa", width=15).grid(row=0, column=0)
tk.Label(frame_titulos, text="Gols Casa", width=10).grid(row=0, column=1)
tk.Label(frame_titulos, text="Gols Visitante", width=12).grid(row=0, column=2)
tk.Label(frame_titulos, text="Time Visitante", width=15).grid(row=0, column=3)
tk.Label(frame_titulos, text="Rodada", width=8).grid(row=0, column=4)
tk.Label(frame_titulos, text="Data (2026...)", width=12).grid(row=0, column=5)
tk.Label(frame_titulos, text="Estádio", width=15).grid(row=0, column=6)

combo_home=ttk.Combobox(frame,values=teams,width=25)
combo_home.grid(row=0,column=0)

entry_home=tk.Entry(frame,width=10)
entry_home.grid(row=0,column=1)

entry_away=tk.Entry(frame,width=10)
entry_away.grid(row=0,column=2)

combo_away=ttk.Combobox(frame,values=teams,width=24)
combo_away.grid(row=0,column=3)

entry_round=tk.Entry(frame,width=10)
entry_round.grid(row=0,column=4)

entry_date=tk.Entry(frame,width=20)
entry_date.grid(row=0,column=5)

combo_stadium=ttk.Combobox(frame,values=stadiums,width=24)
combo_stadium.grid(row=0,column=6)

tk.Button(frame,text="Salvar / Editar",command=save_match).grid(row=1,column=0,columnspan=7,pady=5)
tk.Button(frame,text="Excluir",command=delete_match).grid(row=2,column=0,columnspan=7,pady=5)

lista=ttk.Treeview(root,columns=("id","jogo"),show="headings",height=8)
lista.heading("id",text="ID")
lista.heading("jogo",text="Jogo")
lista.column("id",width=50)
lista.column("jogo",width=800)
lista.pack(pady=10)
lista.bind("<<TreeviewSelect>>",select_match)

tk.Button(root,text="Exportar JSON Jogos",
          command=export_feed).pack(pady=5)

tk.Button(root,
          text="Exportar JSON Tabela",
          command=export_table).pack(pady=5)

recalc()
root.mainloop()
