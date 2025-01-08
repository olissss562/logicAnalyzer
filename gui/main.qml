import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Dialogs


ApplicationWindow {
    width: 640
    height: 480
    visible: true
    title: qsTr("PSI Saleae Analyzátor")
    visibility: "Maximized"

    Image {
        id: psi_logo
        source: "./img/psi_logo.png"
        fillMode: Image.PreserveAspectFit
        anchors.centerIn: parent
        width: Math.max(parent.width / 4, 600)
        height: Math.max(parent.height / 4, 500)
        antialiasing: true
        anchors.margins: 30
    }

    Rectangle {
        id: app_label
        width: Math.min(parent.width / 3, 500)
        height: Math.min(parent.height / 6, 100)
        color: "#6CB12F"
        antialiasing: true
        radius: Math.max(parent.height / 55, 20)
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.margins: 30

        Text {
            id: app_label_text
            text: qsTr("Automatizovaná Analýza")
            anchors.centerIn: app_label
            color: "black"
            font.pointSize: Math.min(parent.width / 15, 28)
        }
    }



    RoundButton {
        id: start_measureing_button
        width: Math.max(parent.width / 10, 170)
        height: Math.max(parent.height / 14, 60)
        text: qsTr("Spustit Měření")

        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: parent.height / 60

        background: Rectangle {
            color: start_measuring_button_mouse_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }

        MouseArea {
            id: start_measuring_button_mouse_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("spustit mereni tlacitko zmacknuto")
            }
        }

        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "black"
    }

    RoundButton {
        id: save_what_button
        width: Math.max(parent.width / 10, 170)
        height: Math.max(parent.height / 14, 60)
        text: qsTr("Ukládání měření")

        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: parent.height / 60

        background: Rectangle {
            color: save_what_button_mouse_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }

        MouseArea {
            id: save_what_button_mouse_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("tlacitko ukladani mereni onclicked")
            }
        }

        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "black"
    }



    RoundButton {
        id: software_iformation_button
        width: Math.max(parent.width / 8, 200)
        height: Math.max(parent.height / 14, 60)
        text: qsTr("Informace o aplikaci")

        anchors.left: parent.left
        anchors.top: parent.top
        anchors.margins: parent.height / 60

        background: Rectangle {
            color: software_iformation_button_mouse_area.containsMouse ? "#0a4a14" : "#6CB12F"
            radius: app_label.radius
        }

        MouseArea {
            id: software_iformation_button_mouse_area
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: {
                console.log("tlacitko software_iformation_button onclicked")
            }
        }

        font.pointSize: Math.min(parent.width / 40, 16)
        palette.buttonText: "black"
    }

    Rectangle{
        id:file_name_rectangle
        border.color: "black"
        radius: 5
        width: 160
        height: 35
        anchors.bottom: file_browser_button.bottom
        anchors.left: parent.left
        anchors.leftMargin: parent.height / 60
        anchors.bottomMargin: 30


        Text{
            id:file_name
            text: qsTr("Najdi svůj vlastní konfigurák")
            anchors.centerIn: file_name_rectangle
        }
    }

    Button {
        id:file_browser_button
        text: "Hledat"
        onClicked: {
            fileDialog.open()
        }
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.margins: parent.height / 60
    }

    FileDialog {
        id: fileDialog
        title: "Choose a file"
        nameFilters: ["JSON files (*.json)", "All files (*)"]
        onAccepted: {
                console.log("Selected file:", selectedFile)
                var filename = my_functions.urlToString(selectedFile)
                file_name.text = filename
                console.log("Accepted, file name:", filename)
            }
    }
}
