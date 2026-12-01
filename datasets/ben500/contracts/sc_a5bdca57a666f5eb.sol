contract Brothel {
    mapping(address => bool) public hasSTD;
    Prostitute[8] public prostitutes;

    struct Prostitute {
        uint stdRisk;
    }

    function hireProstitute(uint index) public payable {
        Prostitute memory prostitute = prostitutes[index];
        if (block.timestamp % prostitute.stdRisk == 0) {
            hasSTD[msg.sender] = true;
        }
        return;
    }
}