/* HefftorLinux install slideshow for Calamares 3.3 (slideshowAPI 2)
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    id: presentation

    readonly property color bg: "#1c1d24"
    readonly property color ink: "#e6e8ff"
    readonly property color muted: "#9aa1b9"
    readonly property color accent: "#8f96f2"

    FontLoader { id: lato; source: "fonts/Lato-Regular.ttf" }
    FontLoader { id: latoBold; source: "fonts/Lato-Bold.ttf" }

    Rectangle {
        anchors.fill: parent
        color: presentation.bg
        z: -1
    }

    Timer {
        id: advanceTimer
        interval: 9000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    // Shared slide layout: eyebrow, title, body and an optional list of
    // key/label pairs, with the bull watermark on the right.
    component HeffSlide: Slide {
        id: s
        property string eyebrow
        property string heading
        property string body
        property var points: []     // [{ k: "Super + Enter", v: "Terminal" }, ...]

        // fill the whole slideshow area instead of the default inset
        x: 0; y: 0
        width: presentation.width
        height: presentation.height
        clip: true

        Rectangle {
            anchors.fill: parent
            color: presentation.bg
        }
        Rectangle {
            // thin gradient rule along the top edge
            width: parent.width; height: 3
            opacity: 0.8
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0.0; color: "#ff3b4e" }
                GradientStop { position: 0.5; color: "#c43fc9" }
                GradientStop { position: 1.0; color: "#7a7cff" }
            }
        }
        Image {
            source: "logo.png"
            width: Math.min(parent.width, parent.height) * 0.62
            height: width
            sourceSize.width: 600
            sourceSize.height: 600
            anchors.right: parent.right
            anchors.rightMargin: parent.width * 0.04
            anchors.verticalCenter: parent.verticalCenter
            fillMode: Image.PreserveAspectFit
            opacity: 0.14
            smooth: true
        }

        Column {
            anchors.left: parent.left
            anchors.leftMargin: parent.width * 0.07
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width * 0.62
            spacing: 14

            Text {
                text: s.eyebrow
                color: presentation.accent
                font.family: latoBold.name
                font.bold: true
                font.pixelSize: 14
                font.letterSpacing: 2.5
                font.capitalization: Font.AllUppercase
            }
            Text {
                width: parent.width
                text: s.heading
                color: presentation.ink
                font.family: latoBold.name
                font.bold: true
                font.pixelSize: 38
                wrapMode: Text.WordWrap
                lineHeight: 1.05
            }
            Rectangle {
                width: 64; height: 4; radius: 2
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: "#ff3b4e" }
                    GradientStop { position: 0.5; color: "#c43fc9" }
                    GradientStop { position: 1.0; color: "#7a7cff" }
                }
            }
            Text {
                width: parent.width
                text: s.body
                color: "#c6cbe6"
                font.family: lato.name
                font.pixelSize: 17
                wrapMode: Text.WordWrap
                lineHeight: 1.25
            }
            Column {
                spacing: 8
                topPadding: 6
                Repeater {
                    model: s.points
                    Row {
                        spacing: 12
                        Rectangle {
                            height: 28
                            width: keyText.implicitWidth + 20
                            radius: 6
                            color: "#2c2f3a"
                            border.color: "#363a4a"
                            Text {
                                id: keyText
                                anchors.centerIn: parent
                                text: modelData.k
                                color: presentation.ink
                                font.family: "JetBrains Mono"
                                font.pixelSize: 13
                            }
                        }
                        Text {
                            anchors.verticalCenter: parent.verticalCenter
                            text: modelData.v
                            color: presentation.muted
                            font.family: lato.name
                            font.pixelSize: 15
                        }
                    }
                }
            }
        }
    }

    HeffSlide {
        eyebrow: qsTr("Welcome")
        heading: qsTr("Thanks for choosing HefftorLinux")
        body: qsTr("Sit back while your new system is installed. This usually takes a few minutes, a little longer if you picked extra software.")
    }

    HeffSlide {
        eyebrow: qsTr("bspwm desktop")
        heading: qsTr("Tiling that stays out of your way")
        body: qsTr("Windows arrange themselves so you never fight for space. Everything is a keystroke away:")
        points: [
            { k: "Super + Enter", v: qsTr("Terminal") },
            { k: "Super + F12", v: qsTr("App launcher") },
            { k: "Super + Shift + Enter", v: qsTr("File manager") },
            { k: "Super + X", v: qsTr("Log out, restart or shut down") }
        ]
    }

    HeffSlide {
        eyebrow: qsTr("Hefftor tools")
        heading: qsTr("Set up your way, without editing files")
        body: qsTr("Hefftor's own apps help you tune the desktop: the Welcome app, Hefflogout, the Polybar editor, the lock screen settings and more.")
    }

    HeffSlide {
        eyebrow: qsTr("Built on Arch")
        heading: qsTr("Rolling release, always current")
        body: qsTr("You get the latest packages straight from Arch Linux plus the Hefftor repositories, and the Arch Wiki is the best Linux documentation around.")
        points: [
            { k: "sudo pacman -Syu", v: qsTr("Update everything") },
            { k: "pacman -Ss name", v: qsTr("Search for software") }
        ]
    }

    HeffSlide {
        eyebrow: qsTr("Make it yours")
        heading: qsTr("Themes, Conky and wallpapers")
        body: qsTr("Swap Polybar layouts, pick a Conky theme, change the lock screen and rotate wallpapers. It all lives in your home folder, so nothing gets in your way.")
    }

    HeffSlide {
        eyebrow: qsTr("Community")
        heading: qsTr("Find help and share your setup")
        body: qsTr("News, guides and downloads are at hefftorlinux.com. Your installation is nearly done.")
    }

    // Slide position dots
    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 18
        spacing: 8
        z: 10
        Repeater {
            model: presentation.slides.length
            Rectangle {
                width: index === presentation.currentSlide ? 22 : 8
                height: 8; radius: 4
                color: index === presentation.currentSlide ? presentation.accent : "#3a3e50"
                Behavior on width { NumberAnimation { duration: 200 } }
            }
        }
    }

    function onActivate() {
        presentation.currentSlide = 0;
    }

    function onLeave() {
    }
}
