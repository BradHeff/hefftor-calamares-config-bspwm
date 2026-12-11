/* HefftorLinux progress sidebar for Calamares 3.3
 *
 * Based on the sample calamares-sidebar.qml shipped with Calamares
 * (SPDX: 2020 Adriaan de Groot, 2021 Anke Boersma, GPL-3.0-or-later).
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
import io.calamares.ui 1.0
import io.calamares.core 1.0

import QtQuick 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: sideBar
    color: Branding.styleString(Branding.SidebarBackground)
    anchors.fill: parent
    implicitWidth: 230

    readonly property color accent: "#8f96f2"
    readonly property color textColor: Branding.styleString(Branding.SidebarText)
    readonly property color currentText: Branding.styleString(Branding.SidebarTextCurrent)
    readonly property color currentBg: Branding.styleString(Branding.SidebarBackgroundCurrent)

    FontLoader { id: lato; source: "fonts/Lato-Regular.ttf" }
    FontLoader { id: latoBold; source: "fonts/Lato-Bold.ttf" }

    // thin gradient edge on the right, matching the logo colours
    Rectangle {
        anchors.right: parent.right
        width: 2; height: parent.height
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#ff3b4e" }
            GradientStop { position: 0.5; color: "#c43fc9" }
            GradientStop { position: 1.0; color: "#7a7cff" }
        }
        opacity: 0.55
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.rightMargin: 2
        spacing: 0

        // ---- header: logo + wordmark ----
        Item {
            Layout.fillWidth: true
            Layout.preferredHeight: header.implicitHeight + 40

            Column {
                id: header
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.top: parent.top
                anchors.topMargin: 22
                spacing: 6

                Image {
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: 72; height: 72
                    source: "file:/" + Branding.imagePath(Branding.ProductLogo)
                    sourceSize.width: 144
                    sourceSize.height: 144
                    fillMode: Image.PreserveAspectFit
                    smooth: true
                }
                Row {
                    anchors.horizontalCenter: parent.horizontalCenter
                    Text {
                        text: "Hefftor"
                        color: "#e6e8ff"
                        font.family: latoBold.name
                        font.bold: true
                        font.pixelSize: 21
                    }
                    Text {
                        text: "Linux"
                        color: sideBar.accent
                        font.family: latoBold.name
                        font.bold: true
                        font.pixelSize: 21
                    }
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: qsTr("Installer")
                    color: sideBar.textColor
                    font.family: lato.name
                    font.pixelSize: 11
                    font.letterSpacing: 2
                    font.capitalization: Font.AllUppercase
                }
            }
        }

        // ---- steps ----
        Repeater {
            model: ViewManager

            Item {
                id: step
                Layout.fillWidth: true
                Layout.leftMargin: 12
                Layout.rightMargin: 12
                Layout.preferredHeight: 36

                readonly property bool isCurrent: index === ViewManager.currentStepIndex
                readonly property bool isDone: index < ViewManager.currentStepIndex

                Rectangle {
                    anchors.fill: parent
                    radius: 8
                    color: step.isCurrent ? sideBar.currentBg : "transparent"
                    Behavior on color { ColorAnimation { duration: 180 } }
                }
                Rectangle {
                    // accent bar on the current step
                    visible: step.isCurrent
                    x: 0; width: 3; radius: 2
                    height: parent.height - 16
                    anchors.verticalCenter: parent.verticalCenter
                    color: sideBar.accent
                }

                Rectangle {
                    id: bullet
                    width: 22; height: 22; radius: 11
                    x: 14
                    anchors.verticalCenter: parent.verticalCenter
                    color: step.isDone ? sideBar.accent : "transparent"
                    border.width: step.isDone ? 0 : 1.5
                    border.color: step.isCurrent ? sideBar.accent : "#4a4f66"
                    Text {
                        anchors.centerIn: parent
                        text: step.isDone ? "✓" : (index + 1)
                        color: step.isDone ? "#14151a" : (step.isCurrent ? sideBar.currentText : sideBar.textColor)
                        font.family: latoBold.name
                        font.bold: true
                        font.pixelSize: 11
                    }
                }

                Text {
                    anchors.left: bullet.right
                    anchors.leftMargin: 12
                    anchors.right: parent.right
                    anchors.rightMargin: 8
                    anchors.verticalCenter: parent.verticalCenter
                    text: display
                    elide: Text.ElideRight
                    color: step.isCurrent ? sideBar.currentText : (step.isDone ? "#c6cbe6" : sideBar.textColor)
                    font.family: step.isCurrent ? latoBold.name : lato.name
                    font.bold: step.isCurrent
                    font.pixelSize: 14
                }
            }
        }

        Item { Layout.fillHeight: true }

        // ---- footer: version above, links below (no overlap at any width) ----
        Column {
            Layout.fillWidth: true
            Layout.bottomMargin: 14
            spacing: 4

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "HefftorLinux " + Branding.string(Branding.ShortVersion)
                color: "#5d6277"
                font.family: lato.name
                font.pixelSize: 11
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 14
                Text {
                    text: qsTr("About")
                    color: aboutMouse.containsMouse ? "#e6e8ff" : "#9aa1b9"
                    font.family: lato.name
                    font.pixelSize: 11
                    MouseArea {
                        id: aboutMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: debug.about()
                    }
                }
                Text {
                    visible: debug.enabled
                    text: qsTr("Debug")
                    color: debugMouse.containsMouse ? "#e6e8ff" : "#9aa1b9"
                    font.family: lato.name
                    font.pixelSize: 11
                    MouseArea {
                        id: debugMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: debug.toggle()
                    }
                }
            }
        }
    }
}
