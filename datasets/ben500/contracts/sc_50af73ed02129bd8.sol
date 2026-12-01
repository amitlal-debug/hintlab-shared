contract SnooKarma {
     
    uint public totalKarmaSupply = 500;

     
    function redeem(uint karmaAmount, uint signatureExpiration) public returns (uint) {
        require(block.timestamp < signatureExpiration, "Signature expired");
        totalKarmaSupply = totalKarmaSupply + karmaAmount;
        assert(totalKarmaSupply >= karmaAmount);
        return totalKarmaSupply;
    }
}