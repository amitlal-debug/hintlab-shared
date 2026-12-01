contract KingOfTheEtherThrone {

    struct Monarch {
        address etherAddress;
        string name;
        uint claimPrice;
        uint coronationTimestamp;
    }

    address wizardAddress;
    uint constant initialClaimPrice = 100 finney;
    uint public currentClaimPrice;
    Monarch public currentMonarch;

     
    function KingOfTheEtherThrone() {
        wizardAddress = msg.sender;
        currentClaimPrice = initialClaimPrice;
        currentMonarch = Monarch(wizardAddress, "[Vacant]", 0, block.timestamp);
    }
}