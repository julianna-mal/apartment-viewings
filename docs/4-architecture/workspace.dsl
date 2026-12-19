workspace "Apartment Viewings" "System for scheduling apartment viewings." {

    model {
        tenant = person "Tenant" "Browses apartments and requests viewings."
        landlord = person "Landlord" "Publishes apartments and manages viewing requests."

        apartmentViewings = softwareSystem "Apartment Viewings" "Organizes apartment viewings and prevents double bookings." {
            webApp = container "Web App" "Displays apartments, available slots and viewing requests." "HTML, JavaScript" "Browser"
            api = container "API" "Processes viewing requests and enforces business rules." "Python"
            database = container "Database" "Stores tenants, landlords, apartments, viewing slots and requests." "SQLite" "Database"
        }

        calendar = softwareSystem "Calendar Service" "Synchronizes confirmed viewing appointments." "External"

        tenant -> webApp "Browses apartments and requests or cancels viewings"
        landlord -> webApp "Publishes apartments and manages viewing requests"
        webApp -> api "Sends requests and receives results" "JSON/HTTP"
        api -> database "Reads and writes viewing data" "SQL"
        api -> calendar "Creates and removes calendar events" "HTTPS"
    }

    views {
        systemContext apartmentViewings "context" {
            include *
            autolayout tb
        }

        container apartmentViewings "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }

            element "Software System" {
                background #1168bd
                color #ffffff
            }

            element "External" {
                background #8a8a8a
                color #ffffff
            }

            element "Container" {
                background #438dd5
                color #ffffff
            }

            element "Database" {
                shape Cylinder
            }

            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
