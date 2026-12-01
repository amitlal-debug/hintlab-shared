contract BranchWallet {

    





    function execute(address recipient, uint amount, bytes transactionData) {
        if (!recipient.call.value(amount)(transactionData)) {
            revert("Transaction failed");
        }
    }
}