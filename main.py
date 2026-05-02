import sys
import sqlite3
from datetime import datetime, timedelta
import random

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QTabWidget, QFrame, QHeaderView, QSizePolicy,
    QDialog, QSpinBox, QComboBox, QScrollArea, QGraphicsDropShadowEffect
)
from PyQt5.QtGui import (
    QIcon, QPixmap, QColor, QPalette, QFont, QPainter, QPen,
    QLinearGradient, QBrush
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QRect, pyqtSignal
from PyQt5.QtChart import (
    QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis,
    QValueAxis, QLineSeries, QPieSeries, QPieSlice
)


# ==================== PALETTE DE COULEURS ====================
COLORS = {
    "bg_dark":       "#0F1117",
    "bg_card":       "#1A1D2E",
    "bg_input":      "#252840",
    "accent":        "#6C63FF",
    "accent_light":  "#8B85FF",
    "accent_glow":   "#6C63FF44",
    "success":       "#00D9A3",
    "warning":       "#FFB347",
    "danger":        "#FF5E7D",
    "text_primary":  "#F0F0FF",
    "text_secondary":"#8B8FA8",
    "border":        "#2E3250",
    "row_alt":       "#1E2135",
}

STYLE_GLOBAL = f"""
QWidget {{
    background-color: {COLORS['bg_dark']};
    color: {COLORS['text_primary']};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
    font-size: 13px;
}}
QTabWidget::pane {{
    border: 1px solid {COLORS['border']};
    border-radius: 12px;
    background: {COLORS['bg_card']};
}}
QTabBar::tab {{
    background: {COLORS['bg_input']};
    color: {COLORS['text_secondary']};
    padding: 10px 24px;
    border-radius: 8px 8px 0 0;
    margin-right: 4px;
    font-weight: 600;
    font-size: 13px;
}}
QTabBar::tab:selected {{
    background: {COLORS['accent']};
    color: white;
}}
QLineEdit {{
    background: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 14px;
    color: {COLORS['text_primary']};
    font-size: 13px;
}}
QLineEdit:focus {{
    border: 1.5px solid {COLORS['accent']};
}}
QSpinBox {{
    background: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 14px;
    color: {COLORS['text_primary']};
}}
QComboBox {{
    background: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 8px 14px;
    color: {COLORS['text_primary']};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QTableWidget {{
    background: {COLORS['bg_card']};
    border: none;
    border-radius: 10px;
    gridline-color: {COLORS['border']};
    outline: none;
}}
QTableWidget::item {{
    padding: 10px;
    border-bottom: 1px solid {COLORS['border']};
}}
QTableWidget::item:selected {{
    background: {COLORS['accent_glow']};
    color: white;
}}
QHeaderView::section {{
    background: {COLORS['bg_input']};
    color: {COLORS['text_secondary']};
    padding: 10px 14px;
    border: none;
    font-weight: 700;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
}}
QScrollBar:vertical {{
    background: {COLORS['bg_card']};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['border']};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
"""

def btn_style(color=None, outlined=False):
    c = color or COLORS['accent']
    if outlined:
        return f"""
        QPushButton {{
            background: transparent;
            border: 1.5px solid {c};
            color: {c};
            border-radius: 8px;
            padding: 9px 20px;
            font-weight: 700;
            font-size: 13px;
        }}
        QPushButton:hover {{
            background: {c}22;
        }}
        QPushButton:pressed {{
            background: {c}44;
        }}
        """
    return f"""
    QPushButton {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {c}, stop:1 {c}cc);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 9px 20px;
        font-weight: 700;
        font-size: 13px;
    }}
    QPushButton:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {c}dd, stop:1 {c});
    }}
    QPushButton:pressed {{
        background: {c}99;
    }}
    """

# ==================== BASE DE DONNÉES ====================
conn = sqlite3.connect("stock_pro.db")
cursor = conn.cursor()

cursor.executescript("""
CREATE TABLE IF NOT EXISTS produits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT UNIQUE NOT NULL,
    categorie TEXT DEFAULT 'Général',
    quantite INTEGER DEFAULT 0,
    seuil INTEGER DEFAULT 5,
    prix_achat REAL DEFAULT 0,
    prix_vente REAL DEFAULT 0,
    date_ajout TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS mouvements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER,
    type TEXT,
    quantite INTEGER,
    note TEXT,
    date TEXT DEFAULT (datetime('now')),
    FOREIGN KEY(produit_id) REFERENCES produits(id)
);
""")
conn.commit()


# ==================== WIDGET CARTE STATISTIQUE ====================
class StatCard(QFrame):
    def __init__(self, title, value, icon, color, parent=None):
        super().__init__(parent)
        self.setFixedHeight(110)
        self.setStyleSheet(f"""
            QFrame {{
                background: {COLORS['bg_card']};
                border-radius: 14px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(color))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)

        icon_lbl = QLabel(icon)
        icon_lbl.setFixedSize(50, 50)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet(f"""
            background: {color}22;
            border-radius: 12px;
            font-size: 22px;
        """)

        text_layout = QVBoxLayout()
        self.value_lbl = QLabel(str(value))
        self.value_lbl.setStyleSheet(f"color: {color}; font-size: 26px; font-weight: 800; background:transparent; border:none;")
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px; font-weight: 600; background:transparent; border:none;")

        text_layout.addWidget(self.value_lbl)
        text_layout.addWidget(title_lbl)

        layout.addWidget(icon_lbl)
        layout.addSpacing(12)
        layout.addLayout(text_layout)
        layout.addStretch()

    def update_value(self, val):
        self.value_lbl.setText(str(val))


# ==================== BOÎTE DE DIALOGUE MOUVEMENT ====================
class MouvementDialog(QDialog):
    def __init__(self, titre, parent=None):
        super().__init__(parent)
        self.setWindowTitle(titre)
        self.setFixedSize(380, 200)
        self.setStyleSheet(f"""
            QDialog {{
                background: {COLORS['bg_card']};
                border-radius: 14px;
            }}
            QLabel {{ background: transparent; color: {COLORS['text_primary']}; }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        layout.addWidget(QLabel(f"<b>{titre}</b>"))

        self.qty = QSpinBox()
        self.qty.setRange(1, 9999)
        self.qty.setValue(1)
        self.qty.setFixedHeight(38)

        self.note = QLineEdit()
        self.note.setPlaceholderText("Note (optionnel)")
        self.note.setFixedHeight(38)

        btn_row = QHBoxLayout()
        btn_ok = QPushButton("Confirmer")
        btn_ok.setStyleSheet(btn_style(COLORS['accent']))
        btn_ok.clicked.connect(self.accept)
        btn_cancel = QPushButton("Annuler")
        btn_cancel.setStyleSheet(btn_style(COLORS['text_secondary'], outlined=True))
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_ok)

        layout.addWidget(QLabel("Quantité :"))
        layout.addWidget(self.qty)
        layout.addWidget(self.note)
        layout.addLayout(btn_row)


# ==================== ONGLET TABLEAU DE BORD ====================
class DashboardTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        # Cartes stats
        cards_row = QHBoxLayout()
        cards_row.setSpacing(14)
        self.card_total    = StatCard("TOTAL PRODUITS",   "0",  "📦", COLORS['accent'])
        self.card_valeur   = StatCard("VALEUR DU STOCK",  "0 DA", "💰", COLORS['success'])
        self.card_alertes  = StatCard("ALERTES STOCK",    "0",  "⚠️",  COLORS['warning'])
        self.card_mvt      = StatCard("MOUVEMENTS (30j)", "0",  "🔄", COLORS['accent_light'])
        for c in [self.card_total, self.card_valeur, self.card_alertes, self.card_mvt]:
            cards_row.addWidget(c)
        layout.addLayout(cards_row)

        # Graphiques
        charts_row = QHBoxLayout()
        charts_row.setSpacing(14)
        self.bar_chart_view = self._build_bar_chart()
        self.pie_chart_view = self._build_pie_chart()
        charts_row.addWidget(self.bar_chart_view, 3)
        charts_row.addWidget(self.pie_chart_view, 2)
        layout.addLayout(charts_row)

        # Graphe mouvements (ligne)
        self.line_chart_view = self._build_line_chart()
        layout.addWidget(self.line_chart_view)

    def _chart_base(self, title):
        chart = QChart()
        chart.setTitle(title)
        chart.setBackgroundBrush(QBrush(QColor(COLORS['bg_card'])))
        chart.setTitleBrush(QBrush(QColor(COLORS['text_primary'])))
        chart.setTitleFont(QFont("Segoe UI", 11, QFont.Bold))
        chart.legend().setLabelColor(QColor(COLORS['text_secondary']))
        chart.legend().setBackgroundVisible(False)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        return chart

    def _chart_view(self, chart):
        view = QChartView(chart)
        view.setRenderHint(QPainter.Antialiasing)
        view.setStyleSheet(f"background: {COLORS['bg_card']}; border-radius: 14px; border: 1px solid {COLORS['border']};")
        return view

    def _build_bar_chart(self):
        self.bar_series = QBarSeries()
        self.bar_chart = self._chart_base("📊 Stock par Produit")
        self.bar_chart.addSeries(self.bar_series)
        self.bar_x_axis = QBarCategoryAxis()
        self.bar_x_axis.setLabelsColor(QColor(COLORS['text_secondary']))
        self.bar_y_axis = QValueAxis()
        self.bar_y_axis.setLabelsColor(QColor(COLORS['text_secondary']))
        self.bar_y_axis.setGridLineColor(QColor(COLORS['border']))
        self.bar_chart.addAxis(self.bar_x_axis, Qt.AlignBottom)
        self.bar_chart.addAxis(self.bar_y_axis, Qt.AlignLeft)
        self.bar_series.attachAxis(self.bar_x_axis)
        self.bar_series.attachAxis(self.bar_y_axis)
        return self._chart_view(self.bar_chart)

    def _build_pie_chart(self):
        self.pie_series = QPieSeries()
        self.pie_chart = self._chart_base("🥧 Répartition Catégories")
        self.pie_chart.addSeries(self.pie_series)
        self.pie_chart.legend().setAlignment(Qt.AlignBottom)
        return self._chart_view(self.pie_chart)

    def _build_line_chart(self):
        self.line_series_in  = QLineSeries()
        self.line_series_in.setName("Entrées")
        self.line_series_in.setColor(QColor(COLORS['success']))
        self.line_series_out = QLineSeries()
        self.line_series_out.setName("Sorties")
        self.line_series_out.setColor(QColor(COLORS['danger']))
        self.line_chart = self._chart_base("📈 Mouvements des 7 Derniers Jours")
        self.line_chart.addSeries(self.line_series_in)
        self.line_chart.addSeries(self.line_series_out)
        self.line_x = QBarCategoryAxis()
        self.line_x.setLabelsColor(QColor(COLORS['text_secondary']))
        self.line_y = QValueAxis()
        self.line_y.setLabelsColor(QColor(COLORS['text_secondary']))
        self.line_y.setGridLineColor(QColor(COLORS['border']))
        self.line_chart.addAxis(self.line_x, Qt.AlignBottom)
        self.line_chart.addAxis(self.line_y, Qt.AlignLeft)
        self.line_series_in.attachAxis(self.line_x)
        self.line_series_in.attachAxis(self.line_y)
        self.line_series_out.attachAxis(self.line_x)
        self.line_series_out.attachAxis(self.line_y)
        v = self._chart_view(self.line_chart)
        v.setFixedHeight(200)
        return v

    def refresh(self):
        # Stats
        cursor.execute("SELECT COUNT(*), SUM(quantite * prix_vente) FROM produits")
        row = cursor.fetchone()
        total = row[0] or 0
        valeur = row[1] or 0
        cursor.execute("SELECT COUNT(*) FROM produits WHERE quantite <= seuil")
        alertes = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM mouvements WHERE date >= datetime('now', '-30 days')")
        mvt = cursor.fetchone()[0]
        self.card_total.update_value(total)
        self.card_valeur.update_value(f"{valeur:,.0f} DA")
        self.card_alertes.update_value(alertes)
        self.card_mvt.update_value(mvt)

        # Bar chart
        cursor.execute("SELECT nom, quantite FROM produits ORDER BY quantite DESC LIMIT 10")
        rows = cursor.fetchall()
        self.bar_series.clear()
        bar_set = QBarSet("Quantité")
        bar_set.setColor(QColor(COLORS['accent']))
        cats = []
        for r in rows:
            bar_set.append(r[1])
            cats.append(r[0][:10])
        self.bar_series.append(bar_set)
        self.bar_x_axis.clear()
        self.bar_x_axis.append(cats)

        # Pie chart
        cursor.execute("SELECT categorie, SUM(quantite) FROM produits GROUP BY categorie")
        cat_rows = cursor.fetchall()
        self.pie_series.clear()
        pie_colors = [COLORS['accent'], COLORS['success'], COLORS['warning'],
                      COLORS['danger'], COLORS['accent_light'], "#FF85A1"]
        for i, (cat, qty) in enumerate(cat_rows):
            s = self.pie_series.append(f"{cat} ({qty})", qty or 0)
            s.setColor(QColor(pie_colors[i % len(pie_colors)]))
            s.setLabelVisible(True)

        # Line chart
        days = [(datetime.now() - timedelta(days=6-i)).strftime("%d/%m") for i in range(7)]
        self.line_x.clear()
        self.line_x.append(days)
        self.line_series_in.clear()
        self.line_series_out.clear()
        for i, day in enumerate(days):
            date_str = (datetime.now() - timedelta(days=6-i)).strftime("%Y-%m-%d")
            cursor.execute("SELECT COALESCE(SUM(quantite),0) FROM mouvements WHERE type='entree' AND date LIKE ?", (date_str+"%",))
            ins = cursor.fetchone()[0]
            cursor.execute("SELECT COALESCE(SUM(quantite),0) FROM mouvements WHERE type='sortie' AND date LIKE ?", (date_str+"%",))
            outs = cursor.fetchone()[0]
            self.line_series_in.append(i, ins)
            self.line_series_out.append(i, outs)


# ==================== ONGLET PRODUITS ====================
class ProduitsTab(QWidget):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Formulaire ajout
        form_frame = QFrame()
        form_frame.setStyleSheet(f"""
            QFrame {{ background: {COLORS['bg_card']}; border-radius: 14px;
                      border: 1px solid {COLORS['border']}; }}
        """)
        form_layout = QGridLayout(form_frame)
        form_layout.setContentsMargins(20, 16, 20, 16)
        form_layout.setSpacing(10)

        lbl = QLabel("➕  Nouveau Produit")
        lbl.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {COLORS['accent']}; background:transparent; border:none;")
        form_layout.addWidget(lbl, 0, 0, 1, 6)

        self.f_nom      = QLineEdit(); self.f_nom.setPlaceholderText("Nom du produit *")
        self.f_cat      = QLineEdit(); self.f_cat.setPlaceholderText("Catégorie")
        self.f_qte      = QLineEdit(); self.f_qte.setPlaceholderText("Quantité initiale")
        self.f_seuil    = QLineEdit(); self.f_seuil.setPlaceholderText("Seuil alerte")
        self.f_pachat   = QLineEdit(); self.f_pachat.setPlaceholderText("Prix achat (DA)")
        self.f_pvente   = QLineEdit(); self.f_pvente.setPlaceholderText("Prix vente (DA)")

        for i, w in enumerate([self.f_nom, self.f_cat, self.f_qte, self.f_seuil, self.f_pachat, self.f_pvente]):
            w.setFixedHeight(38)
            form_layout.addWidget(w, 1, i)

        btn_add = QPushButton("  Ajouter Produit")
        btn_add.setStyleSheet(btn_style(COLORS['accent']))
        btn_add.setFixedHeight(38)
        btn_add.clicked.connect(self.ajouter)
        form_layout.addWidget(btn_add, 2, 0, 1, 2)

        layout.addWidget(form_frame)

        # Barre de recherche
        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Rechercher un produit...")
        self.search.setFixedHeight(40)
        self.search.textChanged.connect(self.charger)

        self.filter_cat = QComboBox()
        self.filter_cat.setFixedHeight(40)
        self.filter_cat.addItem("Toutes catégories")
        self.filter_cat.currentTextChanged.connect(self.charger)

        search_row.addWidget(self.search)
        search_row.addWidget(self.filter_cat)
        layout.addLayout(search_row)

        # Tableau
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Produit", "Catégorie", "Quantité", "Seuil",
            "Prix Achat", "Prix Vente", "Statut", "Marge"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(self.table.styleSheet() + f"""
            QTableWidget {{ alternate-background-color: {COLORS['row_alt']}; }}
        """)
        layout.addWidget(self.table)

        # Boutons actions
        btn_row = QHBoxLayout()
        btn_entree = QPushButton("📥  Entrée Stock")
        btn_entree.setStyleSheet(btn_style(COLORS['success']))
        btn_entree.clicked.connect(self.entree)
        btn_sortie = QPushButton("📤  Sortie Stock")
        btn_sortie.setStyleSheet(btn_style(COLORS['danger']))
        btn_sortie.clicked.connect(self.sortie)
        btn_suppr = QPushButton("🗑️  Supprimer")
        btn_suppr.setStyleSheet(btn_style(COLORS['warning'], outlined=True))
        btn_suppr.clicked.connect(self.supprimer)
        btn_row.addWidget(btn_entree)
        btn_row.addWidget(btn_sortie)
        btn_row.addStretch()
        btn_row.addWidget(btn_suppr)
        layout.addLayout(btn_row)

    def charger(self):
        terme = self.search.text().strip()
        cat   = self.filter_cat.currentText()
        query = "SELECT id, nom, categorie, quantite, seuil, prix_achat, prix_vente FROM produits WHERE 1=1"
        params = []
        if terme:
            query += " AND nom LIKE ?"
            params.append(f"%{terme}%")
        if cat and cat != "Toutes catégories":
            query += " AND categorie=?"
            params.append(cat)
        query += " ORDER BY nom"
        cursor.execute(query, params)
        rows = cursor.fetchall()

        self.table.setRowCount(0)
        for r, (rid, nom, cat, qte, seuil, pa, pv) in enumerate(rows):
            self.table.insertRow(r)
            marge = ((pv - pa) / pa * 100) if pa > 0 else 0
            alerte = qte <= seuil
            vals = [str(rid), nom, cat, str(qte), str(seuil),
                    f"{pa:.2f} DA", f"{pv:.2f} DA",
                    "⚠️ BAS" if alerte else "✅ OK",
                    f"{marge:.1f}%"]
            for c, v in enumerate(vals):
                item = QTableWidgetItem(v)
                item.setTextAlignment(Qt.AlignCenter)
                if c == 7:
                    item.setForeground(QColor(COLORS['danger'] if alerte else COLORS['success']))
                if c == 8:
                    item.setForeground(QColor(COLORS['success'] if marge >= 0 else COLORS['danger']))
                self.table.setItem(r, c, item)

        # Mise à jour filtre catégories
        cursor.execute("SELECT DISTINCT categorie FROM produits ORDER BY categorie")
        cats = [r[0] for r in cursor.fetchall()]
        current = self.filter_cat.currentText()
        self.filter_cat.blockSignals(True)
        self.filter_cat.clear()
        self.filter_cat.addItem("Toutes catégories")
        self.filter_cat.addItems(cats)
        idx = self.filter_cat.findText(current)
        self.filter_cat.setCurrentIndex(idx if idx >= 0 else 0)
        self.filter_cat.blockSignals(False)

    def ajouter(self):
        nom   = self.f_nom.text().strip()
        cat   = self.f_cat.text().strip() or "Général"
        qte   = self.f_qte.text().strip() or "0"
        seuil = self.f_seuil.text().strip() or "5"
        pa    = self.f_pachat.text().strip() or "0"
        pv    = self.f_pvente.text().strip() or "0"
        if not nom:
            QMessageBox.warning(self, "Erreur", "Le nom du produit est obligatoire.")
            return
        try:
            cursor.execute(
                "INSERT INTO produits (nom, categorie, quantite, seuil, prix_achat, prix_vente) VALUES (?,?,?,?,?,?)",
                (nom, cat, int(qte), int(seuil), float(pa), float(pv))
            )
            conn.commit()
            for f in [self.f_nom, self.f_cat, self.f_qte, self.f_seuil, self.f_pachat, self.f_pvente]:
                f.clear()
            self.charger()
            self.changed.emit()
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Produit déjà existant ou erreur : {e}")

    def _get_selected_id(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Info", "Sélectionnez un produit.")
            return None
        return int(self.table.item(row, 0).text())

    def entree(self):
        pid = self._get_selected_id()
        if pid is None: return
        dlg = MouvementDialog("📥 Entrée de Stock", self)
        if dlg.exec_() == QDialog.Accepted:
            qty, note = dlg.qty.value(), dlg.note.text()
            cursor.execute("UPDATE produits SET quantite = quantite + ? WHERE id=?", (qty, pid))
            cursor.execute("INSERT INTO mouvements (produit_id, type, quantite, note) VALUES (?,?,?,?)",
                           (pid, "entree", qty, note))
            conn.commit()
            self.charger()
            self.changed.emit()

    def sortie(self):
        pid = self._get_selected_id()
        if pid is None: return
        dlg = MouvementDialog("📤 Sortie de Stock", self)
        if dlg.exec_() == QDialog.Accepted:
            qty, note = dlg.qty.value(), dlg.note.text()
            cursor.execute("SELECT quantite FROM produits WHERE id=?", (pid,))
            stock_actuel = cursor.fetchone()[0]
            if qty > stock_actuel:
                QMessageBox.warning(self, "Stock insuffisant",
                    f"Stock disponible : {stock_actuel} unités.")
                return
            cursor.execute("UPDATE produits SET quantite = quantite - ? WHERE id=?", (qty, pid))
            cursor.execute("INSERT INTO mouvements (produit_id, type, quantite, note) VALUES (?,?,?,?)",
                           (pid, "sortie", qty, note))
            conn.commit()
            self.charger()
            self.changed.emit()

    def supprimer(self):
        pid = self._get_selected_id()
        if pid is None: return
        rep = QMessageBox.question(self, "Confirmer", "Supprimer ce produit ?",
                                   QMessageBox.Yes | QMessageBox.No)
        if rep == QMessageBox.Yes:
            cursor.execute("DELETE FROM produits WHERE id=?", (pid,))
            cursor.execute("DELETE FROM mouvements WHERE produit_id=?", (pid,))
            conn.commit()
            self.charger()
            self.changed.emit()


# ==================== ONGLET HISTORIQUE ====================
class HistoriqueTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Rechercher dans l'historique...")
        self.search.setFixedHeight(40)
        self.search.textChanged.connect(self.charger)

        self.filter_type = QComboBox()
        self.filter_type.addItems(["Tous", "Entrées", "Sorties"])
        self.filter_type.setFixedHeight(40)
        self.filter_type.currentTextChanged.connect(self.charger)

        search_row.addWidget(self.search)
        search_row.addWidget(self.filter_type)
        layout.addLayout(search_row)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["#", "Produit", "Type", "Quantité", "Note", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def charger(self):
        terme = self.search.text().strip()
        ftype = self.filter_type.currentText()
        query = """SELECT m.id, p.nom, m.type, m.quantite, m.note, m.date
                   FROM mouvements m JOIN produits p ON m.produit_id = p.id
                   WHERE 1=1"""
        params = []
        if terme:
            query += " AND p.nom LIKE ?"
            params.append(f"%{terme}%")
        if ftype == "Entrées":
            query += " AND m.type='entree'"
        elif ftype == "Sorties":
            query += " AND m.type='sortie'"
        query += " ORDER BY m.date DESC LIMIT 200"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        self.table.setRowCount(0)
        for r, (mid, nom, typ, qty, note, date) in enumerate(rows):
            self.table.insertRow(r)
            is_entree = typ == "entree"
            vals = [str(mid), nom,
                    "📥 Entrée" if is_entree else "📤 Sortie",
                    f"+{qty}" if is_entree else f"-{qty}",
                    note or "—", date]
            for c, v in enumerate(vals):
                item = QTableWidgetItem(v)
                item.setTextAlignment(Qt.AlignCenter)
                if c == 2:
                    item.setForeground(QColor(COLORS['success'] if is_entree else COLORS['danger']))
                if c == 3:
                    item.setForeground(QColor(COLORS['success'] if is_entree else COLORS['danger']))
                self.table.setItem(r, c, item)


# ==================== ONGLET ALERTES ====================
class AlertesTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        lbl = QLabel("⚠️  Produits en Rupture ou Seuil Critique")
        lbl.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {COLORS['warning']};")
        layout.addWidget(lbl)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Produit", "Catégorie", "Stock Actuel", "Seuil", "Déficit"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def charger(self):
        cursor.execute("""
            SELECT id, nom, categorie, quantite, seuil, (seuil - quantite)
            FROM produits WHERE quantite <= seuil ORDER BY (seuil - quantite) DESC
        """)
        rows = cursor.fetchall()
        self.table.setRowCount(0)
        for r, row in enumerate(rows):
            self.table.insertRow(r)
            for c, v in enumerate(row):
                item = QTableWidgetItem(str(v))
                item.setTextAlignment(Qt.AlignCenter)
                if row[3] == 0:
                    item.setBackground(QColor(COLORS['danger'] + "44"))
                else:
                    item.setBackground(QColor(COLORS['warning'] + "33"))
                self.table.setItem(r, c, item)


# ==================== FENÊTRE PRINCIPALE ====================
class GestionStock(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("StockPro — Gestion de Stock Professionnelle")
        self.setGeometry(100, 80, 1200, 750)
        self.setMinimumSize(1000, 600)
        self.setStyleSheet(STYLE_GLOBAL)
        self._build_ui()
        self._refresh_all()

        # Timer auto-refresh toutes les 60s
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh_all)
        self.timer.start(60000)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---- Header ----
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS['bg_card']}, stop:1 {COLORS['bg_dark']});
                border-bottom: 1px solid {COLORS['border']};
            }}
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(24, 0, 24, 0)

        title = QLabel("📦  StockPro")
        title.setStyleSheet(f"font-size: 20px; font-weight: 800; color: {COLORS['accent']}; letter-spacing: 1px;")
        subtitle = QLabel("Système de Gestion de Stock")
        subtitle.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']};")

        self.clock_lbl = QLabel()
        self.clock_lbl.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px;")
        self._update_clock()
        clock_timer = QTimer(self)
        clock_timer.timeout.connect(self._update_clock)
        clock_timer.start(1000)

        h_layout.addWidget(title)
        h_layout.addSpacing(10)
        h_layout.addWidget(subtitle)
        h_layout.addStretch()
        h_layout.addWidget(self.clock_lbl)

        root.addWidget(header)

        # ---- Contenu ----
        content = QWidget()
        content.setContentsMargins(0, 0, 0, 0)
        c_layout = QVBoxLayout(content)
        c_layout.setContentsMargins(16, 12, 16, 12)

        self.tabs = QTabWidget()
        self.tab_dash    = DashboardTab()
        self.tab_produits = ProduitsTab()
        self.tab_histo   = HistoriqueTab()
        self.tab_alertes = AlertesTab()

        self.tabs.addTab(self.tab_dash,     "  🏠 Tableau de Bord  ")
        self.tabs.addTab(self.tab_produits, "  📦 Produits  ")
        self.tabs.addTab(self.tab_histo,    "  🔄 Historique  ")
        self.tabs.addTab(self.tab_alertes,  "  ⚠️ Alertes  ")

        self.tab_produits.changed.connect(self._refresh_all)
        c_layout.addWidget(self.tabs)
        root.addWidget(content)

    def _update_clock(self):
        self.clock_lbl.setText(datetime.now().strftime("🕐 %d/%m/%Y  %H:%M:%S"))

    def _refresh_all(self):
        self.tab_dash.refresh()
        self.tab_produits.charger()
        self.tab_histo.charger()
        self.tab_alertes.charger()


# ==================== LANCEMENT ====================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = GestionStock()
    window.show()
    sys.exit(app.exec_())