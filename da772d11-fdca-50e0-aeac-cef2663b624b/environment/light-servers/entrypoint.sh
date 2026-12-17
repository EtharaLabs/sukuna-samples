#!/bin/bash
set -e

export PYTHONPATH=/app:${PYTHONPATH}
export WORKSPACE_ROOT=${WORKSPACE_ROOT:-/workspace}
export COMPLEXMCP_SEED=${COMPLEXMCP_SEED:-42}

mkdir -p "$WORKSPACE_ROOT"
rm -f "${ATLAS_TRIGGER_STATE:-/tmp/atlas_fired_triggers.json}"

# The tool-call log exists from the moment the servers start, so a missing log means the log volume or the servers
# failed, never that the agent made no calls: state_capture.py and the grader treat a missing log as an infra error.
if [ "${LIGHT_SERVERS_LOG_DISABLE:-}" != "1" ]; then
    _tool_log="${LIGHT_SERVERS_TOOL_LOG:-/var/log/light-servers/tool_calls.log}"
    mkdir -p "$(dirname "$_tool_log")"
    touch "$_tool_log"
fi

PIDS=()

cleanup() {
    for PID in "${PIDS[@]}"; do
        kill "$PID" 2>/dev/null || echo "[entrypoint] server $PID had already exited" >&2
    done
    wait
    exit 0
}

trap cleanup INT TERM

declare -A SERVER_CMDS
SERVER_CMDS["math"]="python3 /app/run_server.py run /app/servers/math/app.py --transport http --host 0.0.0.0 --port 8000"
SERVER_CMDS["unit"]="python3 /app/run_server.py -m servers.unit.app --host 0.0.0.0 --port 8001"
SERVER_CMDS["osint"]="python3 /app/run_server.py run /app/servers/osint/app.py --transport http --host 0.0.0.0 --port 8002"
SERVER_CMDS["time"]="python3 /app/run_server.py run /app/servers/time/app.py --transport http --host 0.0.0.0 --port 8003"
SERVER_CMDS["lang"]="python3 /app/run_server.py run /app/servers/lang/app.py --transport http --host 0.0.0.0 --port 8004"
SERVER_CMDS["crypto"]="python3 /app/run_server.py run /app/servers/crypto/app.py --transport http --host 0.0.0.0 --port 8005"
SERVER_CMDS["graphs"]="python3 /app/run_server.py run /app/servers/graphs/app.py --transport http --host 0.0.0.0 --port 8006"
SERVER_CMDS["chem"]="python3 /app/run_server.py run /app/servers/chem/app.py --transport http --host 0.0.0.0 --port 8007"
SERVER_CMDS["url"]="python3 /app/run_server.py run /app/servers/url/app.py --transport http --host 0.0.0.0 --port 8013"
SERVER_CMDS["csv_server"]="python3 /app/run_server.py run /app/servers/csv_server/app.py --transport http --host 0.0.0.0 --port 8014"
SERVER_CMDS["json_server"]="python3 /app/run_server.py run /app/servers/json_server/app.py --transport http --host 0.0.0.0 --port 8015"
SERVER_CMDS["diff"]="python3 /app/run_server.py run /app/servers/diff/app.py --transport http --host 0.0.0.0 --port 8016"
SERVER_CMDS["hash"]="python3 /app/run_server.py run /app/servers/hash/app.py --transport http --host 0.0.0.0 --port 8017"
SERVER_CMDS["color"]="python3 /app/run_server.py run /app/servers/color/app.py --transport http --host 0.0.0.0 --port 8018"
SERVER_CMDS["encoding"]="python3 /app/run_server.py run /app/servers/encoding/app.py --transport http --host 0.0.0.0 --port 8019"
SERVER_CMDS["barcode"]="python3 /app/run_server.py run /app/servers/barcode/app.py --transport http --host 0.0.0.0 --port 8020"
SERVER_CMDS["calendar_math"]="python3 /app/run_server.py run /app/servers/calendar_math/app.py --transport http --host 0.0.0.0 --port 8021"
SERVER_CMDS["currency"]="python3 /app/run_server.py run /app/servers/currency/app.py --transport http --host 0.0.0.0 --port 8022"
SERVER_CMDS["random_server"]="python3 /app/run_server.py run /app/servers/random_server/app.py --transport http --host 0.0.0.0 --port 8023"
SERVER_CMDS["template"]="python3 /app/run_server.py run /app/servers/template/app.py --transport http --host 0.0.0.0 --port 8024"
SERVER_CMDS["filesystem"]="python3 /app/run_server.py run /app/filesystem_server.py --transport http --host 0.0.0.0 --port 8090"
SERVER_CMDS["LightSystem"]="python3 /app/run_server.py run /app/software/LightSystem/app.py --transport http --host 0.0.0.0 --port 9000"
SERVER_CMDS["LightTalk"]="python3 /app/run_server.py run /app/software/LightTalk/app.py --transport http --host 0.0.0.0 --port 9001"
SERVER_CMDS["LightShop"]="python3 /app/run_server.py run /app/software/LightShop/app.py --transport http --host 0.0.0.0 --port 9002"
SERVER_CMDS["LightWeather"]="python3 /app/run_server.py run /app/software/LightWeather/app.py --transport http --host 0.0.0.0 --port 9003"
SERVER_CMDS["LightFlight"]="python3 /app/run_server.py run /app/software/LightFlight/app.py --transport http --host 0.0.0.0 --port 9004"
SERVER_CMDS["LightStock"]="python3 /app/run_server.py run /app/software/LightStock/app.py --transport http --host 0.0.0.0 --port 9005"
SERVER_CMDS["LightNews"]="python3 /app/run_server.py run /app/software/LightNews/app.py --transport http --host 0.0.0.0 --port 9006"
SERVER_CMDS["LightMail"]="python3 /app/run_server.py run /app/software/LightMail/app.py --transport http --host 0.0.0.0 --port 9007"
SERVER_CMDS["LightCalendar"]="python3 /app/run_server.py run /app/software/LightCalendar/app.py --transport http --host 0.0.0.0 --port 9008"
SERVER_CMDS["LightTasks"]="python3 /app/run_server.py run /app/software/LightTasks/app.py --transport http --host 0.0.0.0 --port 9014"
SERVER_CMDS["LightNotes"]="python3 /app/run_server.py run /app/software/LightNotes/app.py --transport http --host 0.0.0.0 --port 9015"
SERVER_CMDS["LightMeet"]="python3 /app/run_server.py run /app/software/LightMeet/app.py --transport http --host 0.0.0.0 --port 9016"
SERVER_CMDS["LightCRM"]="python3 /app/run_server.py run /app/software/LightCRM/app.py --transport http --host 0.0.0.0 --port 9017"
SERVER_CMDS["LightHR"]="python3 /app/run_server.py run /app/software/LightHR/app.py --transport http --host 0.0.0.0 --port 9018"
SERVER_CMDS["LightIssues"]="python3 /app/run_server.py run /app/software/LightIssues/app.py --transport http --host 0.0.0.0 --port 9019"
SERVER_CMDS["LightBudget"]="python3 /app/run_server.py run /app/software/LightBudget/app.py --transport http --host 0.0.0.0 --port 9020"
SERVER_CMDS["LightWallet"]="python3 /app/run_server.py run /app/software/LightWallet/app.py --transport http --host 0.0.0.0 --port 9021"
SERVER_CMDS["LightTax"]="python3 /app/run_server.py run /app/software/LightTax/app.py --transport http --host 0.0.0.0 --port 9022"
SERVER_CMDS["LightAuction"]="python3 /app/run_server.py run /app/software/LightAuction/app.py --transport http --host 0.0.0.0 --port 9023"
SERVER_CMDS["LightSubscription"]="python3 /app/run_server.py run /app/software/LightSubscription/app.py --transport http --host 0.0.0.0 --port 9024"
SERVER_CMDS["LightRide"]="python3 /app/run_server.py run /app/software/LightRide/app.py --transport http --host 0.0.0.0 --port 9025"
SERVER_CMDS["LightHotel"]="python3 /app/run_server.py run /app/software/LightHotel/app.py --transport http --host 0.0.0.0 --port 9026"
SERVER_CMDS["LightRental"]="python3 /app/run_server.py run /app/software/LightRental/app.py --transport http --host 0.0.0.0 --port 9027"
SERVER_CMDS["LightFood"]="python3 /app/run_server.py run /app/software/LightFood/app.py --transport http --host 0.0.0.0 --port 9028"
SERVER_CMDS["LightVideo"]="python3 /app/run_server.py run /app/software/LightVideo/app.py --transport http --host 0.0.0.0 --port 9029"
SERVER_CMDS["LightPodcast"]="python3 /app/run_server.py run /app/software/LightPodcast/app.py --transport http --host 0.0.0.0 --port 9030"
SERVER_CMDS["LightPhoto"]="python3 /app/run_server.py run /app/software/LightPhoto/app.py --transport http --host 0.0.0.0 --port 9031"
SERVER_CMDS["LightRead"]="python3 /app/run_server.py run /app/software/LightRead/app.py --transport http --host 0.0.0.0 --port 9032"
SERVER_CMDS["LightForum"]="python3 /app/run_server.py run /app/software/LightForum/app.py --transport http --host 0.0.0.0 --port 9033"
SERVER_CMDS["LightHome"]="python3 /app/run_server.py run /app/software/LightHome/app.py --transport http --host 0.0.0.0 --port 9034"
SERVER_CMDS["LightSecurity"]="python3 /app/run_server.py run /app/software/LightSecurity/app.py --transport http --host 0.0.0.0 --port 9035"
SERVER_CMDS["LightEnergy"]="python3 /app/run_server.py run /app/software/LightEnergy/app.py --transport http --host 0.0.0.0 --port 9036"
SERVER_CMDS["LightFitness"]="python3 /app/run_server.py run /app/software/LightFitness/app.py --transport http --host 0.0.0.0 --port 9037"
SERVER_CMDS["LightMed"]="python3 /app/run_server.py run /app/software/LightMed/app.py --transport http --host 0.0.0.0 --port 9038"
SERVER_CMDS["LightLearn"]="python3 /app/run_server.py run /app/software/LightLearn/app.py --transport http --host 0.0.0.0 --port 9039"
SERVER_CMDS["LightVault"]="python3 /app/run_server.py run /app/software/LightVault/app.py --transport http --host 0.0.0.0 --port 9040"
SERVER_CMDS["LightDrive"]="python3 /app/run_server.py run /app/software/LightDrive/app.py --transport http --host 0.0.0.0 --port 9041"
SERVER_CMDS["LightSign"]="python3 /app/run_server.py run /app/software/LightSign/app.py --transport http --host 0.0.0.0 --port 9042"
SERVER_CMDS["LightGame"]="python3 /app/run_server.py run /app/software/LightGame/app.py --transport http --host 0.0.0.0 --port 9043"
SERVER_CMDS["LightActiveCampaign"]="python3 /app/run_server.py run /app/software/LightActiveCampaign/app.py --transport http --host 0.0.0.0 --port 9044"
SERVER_CMDS["LightAirbnb"]="python3 /app/run_server.py run /app/software/LightAirbnb/app.py --transport http --host 0.0.0.0 --port 9045"
SERVER_CMDS["LightAirtable"]="python3 /app/run_server.py run /app/software/LightAirtable/app.py --transport http --host 0.0.0.0 --port 9046"
SERVER_CMDS["LightAlgolia"]="python3 /app/run_server.py run /app/software/LightAlgolia/app.py --transport http --host 0.0.0.0 --port 9047"
SERVER_CMDS["LightAlpaca"]="python3 /app/run_server.py run /app/software/LightAlpaca/app.py --transport http --host 0.0.0.0 --port 9048"
SERVER_CMDS["LightAmadeus"]="python3 /app/run_server.py run /app/software/LightAmadeus/app.py --transport http --host 0.0.0.0 --port 9049"
SERVER_CMDS["LightAmazonSeller"]="python3 /app/run_server.py run /app/software/LightAmazonSeller/app.py --transport http --host 0.0.0.0 --port 9050"
SERVER_CMDS["LightAmplitude"]="python3 /app/run_server.py run /app/software/LightAmplitude/app.py --transport http --host 0.0.0.0 --port 9051"
SERVER_CMDS["LightAsana"]="python3 /app/run_server.py run /app/software/LightAsana/app.py --transport http --host 0.0.0.0 --port 9052"
SERVER_CMDS["LightBambooHR"]="python3 /app/run_server.py run /app/software/LightBambooHR/app.py --transport http --host 0.0.0.0 --port 9053"
SERVER_CMDS["LightBigCommerce"]="python3 /app/run_server.py run /app/software/LightBigCommerce/app.py --transport http --host 0.0.0.0 --port 9054"
SERVER_CMDS["LightBinance"]="python3 /app/run_server.py run /app/software/LightBinance/app.py --transport http --host 0.0.0.0 --port 9055"
SERVER_CMDS["LightBox"]="python3 /app/run_server.py run /app/software/LightBox/app.py --transport http --host 0.0.0.0 --port 9056"
SERVER_CMDS["LightCalendly"]="python3 /app/run_server.py run /app/software/LightCalendly/app.py --transport http --host 0.0.0.0 --port 9057"
SERVER_CMDS["LightCloudflare"]="python3 /app/run_server.py run /app/software/LightCloudflare/app.py --transport http --host 0.0.0.0 --port 9058"
SERVER_CMDS["LightCoinbase"]="python3 /app/run_server.py run /app/software/LightCoinbase/app.py --transport http --host 0.0.0.0 --port 9059"
SERVER_CMDS["LightConfluence"]="python3 /app/run_server.py run /app/software/LightConfluence/app.py --transport http --host 0.0.0.0 --port 9060"
SERVER_CMDS["LightContentful"]="python3 /app/run_server.py run /app/software/LightContentful/app.py --transport http --host 0.0.0.0 --port 9061"
SERVER_CMDS["LightDatadog"]="python3 /app/run_server.py run /app/software/LightDatadog/app.py --transport http --host 0.0.0.0 --port 9062"
SERVER_CMDS["LightDiscord"]="python3 /app/run_server.py run /app/software/LightDiscord/app.py --transport http --host 0.0.0.0 --port 9063"
SERVER_CMDS["LightDocuSign"]="python3 /app/run_server.py run /app/software/LightDocuSign/app.py --transport http --host 0.0.0.0 --port 9064"
SERVER_CMDS["LightDoorDash"]="python3 /app/run_server.py run /app/software/LightDoorDash/app.py --transport http --host 0.0.0.0 --port 9065"
SERVER_CMDS["LightDropbox"]="python3 /app/run_server.py run /app/software/LightDropbox/app.py --transport http --host 0.0.0.0 --port 9066"
SERVER_CMDS["LightEtsy"]="python3 /app/run_server.py run /app/software/LightEtsy/app.py --transport http --host 0.0.0.0 --port 9067"
SERVER_CMDS["LightEventbrite"]="python3 /app/run_server.py run /app/software/LightEventbrite/app.py --transport http --host 0.0.0.0 --port 9068"
SERVER_CMDS["LightFedEx"]="python3 /app/run_server.py run /app/software/LightFedEx/app.py --transport http --host 0.0.0.0 --port 9069"
SERVER_CMDS["LightFigma"]="python3 /app/run_server.py run /app/software/LightFigma/app.py --transport http --host 0.0.0.0 --port 9070"
SERVER_CMDS["LightFreshdesk"]="python3 /app/run_server.py run /app/software/LightFreshdesk/app.py --transport http --host 0.0.0.0 --port 9071"
SERVER_CMDS["LightGithub"]="python3 /app/run_server.py run /app/software/LightGithub/app.py --transport http --host 0.0.0.0 --port 9072"
SERVER_CMDS["LightGitlab"]="python3 /app/run_server.py run /app/software/LightGitlab/app.py --transport http --host 0.0.0.0 --port 9073"
SERVER_CMDS["LightGmail"]="python3 /app/run_server.py run /app/software/LightGmail/app.py --transport http --host 0.0.0.0 --port 9074"
SERVER_CMDS["LightGoogleAnalytics"]="python3 /app/run_server.py run /app/software/LightGoogleAnalytics/app.py --transport http --host 0.0.0.0 --port 9075"
SERVER_CMDS["LightGoogleCalendar"]="python3 /app/run_server.py run /app/software/LightGoogleCalendar/app.py --transport http --host 0.0.0.0 --port 9076"
SERVER_CMDS["LightGoogleClassroom"]="python3 /app/run_server.py run /app/software/LightGoogleClassroom/app.py --transport http --host 0.0.0.0 --port 9077"
SERVER_CMDS["LightGoogleDrive"]="python3 /app/run_server.py run /app/software/LightGoogleDrive/app.py --transport http --host 0.0.0.0 --port 9078"
SERVER_CMDS["LightGoogleMaps"]="python3 /app/run_server.py run /app/software/LightGoogleMaps/app.py --transport http --host 0.0.0.0 --port 9079"
SERVER_CMDS["LightGreenhouse"]="python3 /app/run_server.py run /app/software/LightGreenhouse/app.py --transport http --host 0.0.0.0 --port 9080"
SERVER_CMDS["LightGusto"]="python3 /app/run_server.py run /app/software/LightGusto/app.py --transport http --host 0.0.0.0 --port 9081"
SERVER_CMDS["LightHubspot"]="python3 /app/run_server.py run /app/software/LightHubspot/app.py --transport http --host 0.0.0.0 --port 9082"
SERVER_CMDS["LightInstacart"]="python3 /app/run_server.py run /app/software/LightInstacart/app.py --transport http --host 0.0.0.0 --port 9083"
SERVER_CMDS["LightInstagram"]="python3 /app/run_server.py run /app/software/LightInstagram/app.py --transport http --host 0.0.0.0 --port 9084"
SERVER_CMDS["LightIntercom"]="python3 /app/run_server.py run /app/software/LightIntercom/app.py --transport http --host 0.0.0.0 --port 9085"
SERVER_CMDS["LightJira"]="python3 /app/run_server.py run /app/software/LightJira/app.py --transport http --host 0.0.0.0 --port 9086"
SERVER_CMDS["LightKlaviyo"]="python3 /app/run_server.py run /app/software/LightKlaviyo/app.py --transport http --host 0.0.0.0 --port 9087"
SERVER_CMDS["LightKraken"]="python3 /app/run_server.py run /app/software/LightKraken/app.py --transport http --host 0.0.0.0 --port 9088"
SERVER_CMDS["LightKubernetes"]="python3 /app/run_server.py run /app/software/LightKubernetes/app.py --transport http --host 0.0.0.0 --port 9089"
SERVER_CMDS["LightLinear"]="python3 /app/run_server.py run /app/software/LightLinear/app.py --transport http --host 0.0.0.0 --port 9090"
SERVER_CMDS["LightLinkedIn"]="python3 /app/run_server.py run /app/software/LightLinkedIn/app.py --transport http --host 0.0.0.0 --port 9091"
SERVER_CMDS["LightMailchimp"]="python3 /app/run_server.py run /app/software/LightMailchimp/app.py --transport http --host 0.0.0.0 --port 9092"
SERVER_CMDS["LightMailgun"]="python3 /app/run_server.py run /app/software/LightMailgun/app.py --transport http --host 0.0.0.0 --port 9093"
SERVER_CMDS["LightMicrosoftTeams"]="python3 /app/run_server.py run /app/software/LightMicrosoftTeams/app.py --transport http --host 0.0.0.0 --port 9094"
SERVER_CMDS["LightMixpanel"]="python3 /app/run_server.py run /app/software/LightMixpanel/app.py --transport http --host 0.0.0.0 --port 9095"
SERVER_CMDS["LightMonday"]="python3 /app/run_server.py run /app/software/LightMonday/app.py --transport http --host 0.0.0.0 --port 9096"
SERVER_CMDS["LightMyFitnessPal"]="python3 /app/run_server.py run /app/software/LightMyFitnessPal/app.py --transport http --host 0.0.0.0 --port 9097"
SERVER_CMDS["LightNASA"]="python3 /app/run_server.py run /app/software/LightNASA/app.py --transport http --host 0.0.0.0 --port 9098"
SERVER_CMDS["LightNotion"]="python3 /app/run_server.py run /app/software/LightNotion/app.py --transport http --host 0.0.0.0 --port 9099"
SERVER_CMDS["LightObsidian"]="python3 /app/run_server.py run /app/software/LightObsidian/app.py --transport http --host 0.0.0.0 --port 9100"
SERVER_CMDS["LightOkta"]="python3 /app/run_server.py run /app/software/LightOkta/app.py --transport http --host 0.0.0.0 --port 9101"
SERVER_CMDS["LightOpenLibrary"]="python3 /app/run_server.py run /app/software/LightOpenLibrary/app.py --transport http --host 0.0.0.0 --port 9102"
SERVER_CMDS["LightOpenWeather"]="python3 /app/run_server.py run /app/software/LightOpenWeather/app.py --transport http --host 0.0.0.0 --port 9103"
SERVER_CMDS["LightOutlook"]="python3 /app/run_server.py run /app/software/LightOutlook/app.py --transport http --host 0.0.0.0 --port 9104"
SERVER_CMDS["LightPagerDuty"]="python3 /app/run_server.py run /app/software/LightPagerDuty/app.py --transport http --host 0.0.0.0 --port 9105"
SERVER_CMDS["LightPayPal"]="python3 /app/run_server.py run /app/software/LightPayPal/app.py --transport http --host 0.0.0.0 --port 9106"
SERVER_CMDS["LightPinterest"]="python3 /app/run_server.py run /app/software/LightPinterest/app.py --transport http --host 0.0.0.0 --port 9107"
SERVER_CMDS["LightPlaid"]="python3 /app/run_server.py run /app/software/LightPlaid/app.py --transport http --host 0.0.0.0 --port 9108"
SERVER_CMDS["LightPostHog"]="python3 /app/run_server.py run /app/software/LightPostHog/app.py --transport http --host 0.0.0.0 --port 9109"
SERVER_CMDS["LightQuickBooks"]="python3 /app/run_server.py run /app/software/LightQuickBooks/app.py --transport http --host 0.0.0.0 --port 9110"
SERVER_CMDS["LightReddit"]="python3 /app/run_server.py run /app/software/LightReddit/app.py --transport http --host 0.0.0.0 --port 9111"
SERVER_CMDS["LightRing"]="python3 /app/run_server.py run /app/software/LightRing/app.py --transport http --host 0.0.0.0 --port 9112"
SERVER_CMDS["LightSalesforce"]="python3 /app/run_server.py run /app/software/LightSalesforce/app.py --transport http --host 0.0.0.0 --port 9113"
SERVER_CMDS["LightSegment"]="python3 /app/run_server.py run /app/software/LightSegment/app.py --transport http --host 0.0.0.0 --port 9114"
SERVER_CMDS["LightSendGrid"]="python3 /app/run_server.py run /app/software/LightSendGrid/app.py --transport http --host 0.0.0.0 --port 9115"
SERVER_CMDS["LightSentry"]="python3 /app/run_server.py run /app/software/LightSentry/app.py --transport http --host 0.0.0.0 --port 9116"
SERVER_CMDS["LightServiceNow"]="python3 /app/run_server.py run /app/software/LightServiceNow/app.py --transport http --host 0.0.0.0 --port 9117"
SERVER_CMDS["LightShippo"]="python3 /app/run_server.py run /app/software/LightShippo/app.py --transport http --host 0.0.0.0 --port 9118"
SERVER_CMDS["LightSlack"]="python3 /app/run_server.py run /app/software/LightSlack/app.py --transport http --host 0.0.0.0 --port 9119"
SERVER_CMDS["LightSpotify"]="python3 /app/run_server.py run /app/software/LightSpotify/app.py --transport http --host 0.0.0.0 --port 9120"
SERVER_CMDS["LightSquare"]="python3 /app/run_server.py run /app/software/LightSquare/app.py --transport http --host 0.0.0.0 --port 9121"
SERVER_CMDS["LightStrava"]="python3 /app/run_server.py run /app/software/LightStrava/app.py --transport http --host 0.0.0.0 --port 9122"
SERVER_CMDS["LightStripe"]="python3 /app/run_server.py run /app/software/LightStripe/app.py --transport http --host 0.0.0.0 --port 9123"
SERVER_CMDS["LightTMDB"]="python3 /app/run_server.py run /app/software/LightTMDB/app.py --transport http --host 0.0.0.0 --port 9124"
SERVER_CMDS["LightTelegram"]="python3 /app/run_server.py run /app/software/LightTelegram/app.py --transport http --host 0.0.0.0 --port 9125"
SERVER_CMDS["LightTicketmaster"]="python3 /app/run_server.py run /app/software/LightTicketmaster/app.py --transport http --host 0.0.0.0 --port 9126"
SERVER_CMDS["LightTrello"]="python3 /app/run_server.py run /app/software/LightTrello/app.py --transport http --host 0.0.0.0 --port 9127"
SERVER_CMDS["LightTwilio"]="python3 /app/run_server.py run /app/software/LightTwilio/app.py --transport http --host 0.0.0.0 --port 9128"
SERVER_CMDS["LightTwitch"]="python3 /app/run_server.py run /app/software/LightTwitch/app.py --transport http --host 0.0.0.0 --port 9129"
SERVER_CMDS["LightTwitter"]="python3 /app/run_server.py run /app/software/LightTwitter/app.py --transport http --host 0.0.0.0 --port 9130"
SERVER_CMDS["LightTypeform"]="python3 /app/run_server.py run /app/software/LightTypeform/app.py --transport http --host 0.0.0.0 --port 9131"
SERVER_CMDS["LightUPS"]="python3 /app/run_server.py run /app/software/LightUPS/app.py --transport http --host 0.0.0.0 --port 9132"
SERVER_CMDS["LightUber"]="python3 /app/run_server.py run /app/software/LightUber/app.py --transport http --host 0.0.0.0 --port 9133"
SERVER_CMDS["LightVimeo"]="python3 /app/run_server.py run /app/software/LightVimeo/app.py --transport http --host 0.0.0.0 --port 9134"
SERVER_CMDS["LightWebflow"]="python3 /app/run_server.py run /app/software/LightWebflow/app.py --transport http --host 0.0.0.0 --port 9135"
SERVER_CMDS["LightWhatsApp"]="python3 /app/run_server.py run /app/software/LightWhatsApp/app.py --transport http --host 0.0.0.0 --port 9136"
SERVER_CMDS["LightWooCommerce"]="python3 /app/run_server.py run /app/software/LightWooCommerce/app.py --transport http --host 0.0.0.0 --port 9137"
SERVER_CMDS["LightWordPress"]="python3 /app/run_server.py run /app/software/LightWordPress/app.py --transport http --host 0.0.0.0 --port 9138"
SERVER_CMDS["LightXero"]="python3 /app/run_server.py run /app/software/LightXero/app.py --transport http --host 0.0.0.0 --port 9139"
SERVER_CMDS["LightYelp"]="python3 /app/run_server.py run /app/software/LightYelp/app.py --transport http --host 0.0.0.0 --port 9140"
SERVER_CMDS["LightYouTube"]="python3 /app/run_server.py run /app/software/LightYouTube/app.py --transport http --host 0.0.0.0 --port 9141"
SERVER_CMDS["LightZendesk"]="python3 /app/run_server.py run /app/software/LightZendesk/app.py --transport http --host 0.0.0.0 --port 9142"
SERVER_CMDS["LightZillow"]="python3 /app/run_server.py run /app/software/LightZillow/app.py --transport http --host 0.0.0.0 --port 9143"
SERVER_CMDS["LightZoom"]="python3 /app/run_server.py run /app/software/LightZoom/app.py --transport http --host 0.0.0.0 --port 9144"

_log_file=""
if [ -n "${OUTPUT_DIR:-}" ]; then
    _log_file="${OUTPUT_DIR}/server_logs.log"
    > "$_log_file"
fi

if [ -z "${ENABLED_SERVERS:-}" ]; then
    echo "Starting all ${#SERVER_CMDS[@]} servers..."
    for name in "${!SERVER_CMDS[@]}"; do
        if [ -n "$_log_file" ]; then
            eval "${SERVER_CMDS[$name]}" 2>&1 | awk -v n="$name" '{print "["n"] "$0; fflush()}' >> "$_log_file" &
        else
            eval "${SERVER_CMDS[$name]}" &
        fi
        PIDS+=($!)
    done
else
    echo "Starting servers: ${ENABLED_SERVERS}"
    IFS=',' read -ra SERVERS <<< "$ENABLED_SERVERS"
    for name in "${SERVERS[@]}"; do
        name="${name// /}"
        cmd="${SERVER_CMDS[$name]:-}"
        if [ -z "$cmd" ]; then
            echo "WARNING: Unknown server '$name', skipping"
            continue
        fi
        echo "Starting $name..."
        if [ -n "$_log_file" ]; then
            eval "$cmd" 2>&1 | awk -v n="$name" '{print "["n"] "$0; fflush()}' >> "$_log_file" &
        else
            eval "$cmd" &
        fi
        PIDS+=($!)
    done
fi

# Readiness. The launch loop above only proves fork() succeeded; a server that
# dies on import is indistinguishable from one serving happily until an agent's
# tool call fails mid-trajectory. health_check.py polls every port it just
# started and prints one line per server.
#
# A DOWN server is reported, not fatal: it must not stop the container. The servers
# that DID come up are still usable, and the health lines are the evidence of
# which is which. Exiting here would replace a partial fleet with no fleet.
echo "Servers started. Probing readiness..."
if [ -n "${OUTPUT_DIR:-}" ]; then
    export HEALTH_LOG="${OUTPUT_DIR}/light_servers_health_probe.log"
fi
python3 /app/health_check.py || echo "[entrypoint] health check found a DOWN server; keeping the servers that came up" >&2

wait || echo "[entrypoint] a light server exited with status $?" >&2
