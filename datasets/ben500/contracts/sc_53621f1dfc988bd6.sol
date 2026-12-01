contract MyEtherBank {

    uint256 private bankDonations = 0;

     
    function BankOwner_WithdrawDonations() public {
        if (bankDonations > 0) {
            uint256 donationAmount = bankDonations;
            bankDonations = 0;
            if (!msg.sender.call.value(donationAmount)()) { throw; }
        }
    }
}